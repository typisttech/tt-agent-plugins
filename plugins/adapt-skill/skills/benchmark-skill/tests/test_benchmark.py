"""Offline runner tests. Codex CLI completion is simulated inside the test harness."""

import csv
import json
import os
import shutil
import socket
import subprocess
import sys
import tempfile
import tomllib
import unittest
from dataclasses import replace
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import benchmark as b
import benchmark_install as installer
from benchmark_driver import prune
from benchmark_results import Results, token_usage


MANUAL = {"kind": "manual", "rubric": "Describe the resulting draft.", "evaluator": "reviewer"}


def jsonl(*events):
    return "\n".join(map(json.dumps, events))


def completion(response="Updated the draft.", **metadata):
    events = [
        {"type": "thread.started", "thread_id": "session-id"},
        {"type": "turn.started"},
        {
            "type": "item.completed",
            "item": {
                "id": "item_0",
                "type": "command_execution",
                "aggregated_output": "private tool output",
            },
        },
        {
            "type": "item.completed",
            "item": {
                "id": "progress",
                "type": "agent_message",
                "phase": "commentary",
                "text": "I am checking the draft.",
            },
        },
    ]
    if response is not None:
        events.append({
            "type": "item.completed",
            "item": {"id": "item_1", "type": "agent_message", "text": response},
        })
    events.append({"type": "turn.completed", "usage": {"input_tokens": 12}, **metadata})
    return jsonl(*events)


class Benchmark(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.run_dir = self.root / "run"
        self.fixture = self.root / "fixture.json"
        self.passing = self.root / "pass.json"
        files = {"nested/file": "before", "AGENTS.md": "Keep the draft local."}
        self.fixture.write_text(json.dumps({"files": files}))
        self.passing.write_text(json.dumps({
            "files": files,
            "working_tree_changes": {"nested/file": "after"},
        }))
        self.checks = self.root / "checks"
        self.checks.mkdir()
        self.grader = self.checks / "verify"
        self.grader.write_text("""#!/bin/sh
set -eu
test "$1" = sample || exit 2
test ! -e /home/.codex/config.toml
if (printf x >> /checks/verify) 2>/dev/null; then exit 1; fi
printf 'grader working copy' > grader-only
value=$(cat nested/file)
if test "$value" = after; then result=pass; else result=fail; fi
printf '{"case":"sample","outcome":"%s"}' "$result"
""")
        self.grader.chmod(0o755)
        runtime = self.root / "runtime"
        runtime.mkdir()
        for name in ("codex", "codex-code-mode-host", "codex-exec-server"):
            stub = runtime / name
            stub.write_text("""#!/bin/sh
case "$*" in
    --help|--version) printf 'offline fixture\\n' ;;
    'exec --help') printf '%s\\n' '--json --effort --model --sandbox' ;;
    *) printf 'Unexpected runtime arguments: %s\\n' "$*" >&2; exit 2 ;;
esac
""")
            stub.chmod(0o755)
        self.enterContext(patch.dict(os.environ, {
            "PATH": str(runtime) + os.pathsep + os.environ["PATH"],
        }))
        self.command = b.run
        self.inference = []

    def plan(
        self, grading=None, criteria="Writes the draft", prompt="Improve the draft.", *, run_dir=None,
        **options,
    ):
        if grading is None:
            grading = {"kind": "executable"}
            options.setdefault("controls", {"sample": {"pass": self.passing, "fail": self.fixture}})
        run_dir = run_dir or self.run_dir
        case = b.freeze(run_dir, "sample", prompt, criteria, self.fixture, grading, self.checks)
        options.setdefault("variants", {"baseline": ()})
        options.setdefault("pairs", (("mock", "low"),))
        return b.Plan(run_dir, {"sample": case}, **options)

    def fake_inference(self, respond):
        def execute(prefix, *command, **kwargs):
            if command[:2] != ("codex", "exec") or command[2:] == ("--help",):
                return self.command(prefix, *command, **kwargs)
            self.assertIn("--json", command)
            self.inference.append((prefix, command, kwargs))
            return respond(prefix, command, kwargs)

        self.enterContext(patch.object(b, "run", side_effect=execute))

    def recorded(self, result):
        path = self.run_dir / "attempts" / (result["attempt_id"] + ".json")
        value = json.loads(path.read_text())
        self.assertEqual(value, result)
        return path

    def test_fixture_preserves_unstaged_edits(self):
        work = self.root / "repo"
        b.materialize(self.passing, work)
        self.assertEqual((work / "nested/file").read_text(), "after")
        committed = subprocess.check_output(
            ["git", "-C", str(work), "show", "HEAD:nested/file"], text=True,
        )
        self.assertEqual(committed, "before")
        self.fixture.write_text('{"files":{"../escape":"bad"}}')
        with self.assertRaises(ValueError):
            b.materialize(self.fixture, self.root / "invalid")

    def test_materialized_fixture_commit_is_independent_of_git_dates(self):
        run_git = subprocess.run

        def commit_at(name, host_date):
            def git_with_fallback_dates(*args, env, **kwargs):
                return run_git(*args, env={
                    "GIT_AUTHOR_DATE": host_date,
                    "GIT_COMMITTER_DATE": host_date,
                    **env,
                }, **kwargs)

            work = self.root / name
            with patch.object(b.subprocess, "run", side_effect=git_with_fallback_dates):
                b.materialize(self.fixture, work)
            return subprocess.check_output(
                ["git", "-C", str(work), "show", "-s", "--format=%H %at %ct", "HEAD"], text=True,
            )

        self.assertEqual(commit_at("first", "2020-06-05T12:34:56Z"), commit_at("second", "2025-06-05T12:34:56Z"))

    def test_skill_inputs_require_reviewed_files_outside_discovery_paths(self):
        for index, name in enumerate((
            ".agents/skills/x/SKILL.md", ".codex/skills/x/SKILL.md", "x/source.md", "missing/SKILL.md",
        )):
            files = {} if name.startswith("missing") else {name: "sample"}
            self.fixture.write_text(json.dumps({"files": files, "skill_inputs": [name]}))
            with self.subTest(name=name), self.assertRaisesRegex(ValueError, "invalid skill input"):
                b.materialize(self.fixture, self.root / str(index))

    def test_freeze_binds_grader_dependencies_and_rubric(self):
        def freeze(name, grading):
            return b.freeze(
                self.root / name, "sample", "task", "criterion", self.fixture, grading, self.checks
            )

        first = freeze("first", MANUAL)
        self.assertEqual(first, freeze("same", MANUAL))
        other_rubric = freeze("rubric", MANUAL | {"rubric": "Judge concision."})
        self.assertNotEqual(first["grader_sha256"], other_rubric["grader_sha256"])
        (self.checks / "empty-dependency").mkdir()
        other_checks = freeze("checks", MANUAL)
        self.assertNotEqual(first["grader_sha256"], other_checks["grader_sha256"])
        self.assertNotEqual(first["input_sha256"], other_checks["input_sha256"])
        self.assertEqual(first["fixture_sha256"], other_checks["fixture_sha256"])
        self.assertFalse((self.root / "first/checks/sample/empty-dependency").exists())

    def test_trace_grading_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "unknown"):
            self.plan({"kind": "trace", "skill": "example", "expect": "loaded"})

    def test_invalid_prompt_is_rejected_before_freezing_files(self):
        for index, prompt in enumerate((None, 42, {"text": "task"}, "", " \t\n")):
            run_dir = self.root / f"invalid-prompt-{index}"
            with self.subTest(prompt=prompt):
                with self.assertRaisesRegex(ValueError, "prompt"):
                    self.plan(MANUAL, prompt=prompt, run_dir=run_dir)
                self.assertFalse(run_dir.exists())

    def test_prepare_rejects_changed_frozen_inputs_before_controls(self):
        (self.checks / "empty-dependency").mkdir()
        with patch.object(b, "check_grader") as grader:
            for field in ("prompt", "criteria", "fixture_sha256", "grader_sha256"):
                plan = self.plan(run_dir=self.root / field)
                case = plan.cases["sample"]
                changed = replace(plan, cases={"sample": case | {field: "changed"}})
                with self.subTest(field=field), self.assertRaisesRegex(ValueError, "changed after freezing"):
                    b.prepare(changed)
            fixture_plan = self.plan(run_dir=self.root / "changed-fixture")
            fixture = fixture_plan.run_dir / "fixtures/sample.json"
            fixture.write_bytes(fixture.read_bytes() + b"\n")
            with self.assertRaisesRegex(ValueError, "fixture changed"):
                b.prepare(fixture_plan)
            grader_plan = self.plan(run_dir=self.root / "changed-grader")
            empty = grader_plan.run_dir / "checks/sample/empty-dependency"
            empty.chmod(empty.stat().st_mode ^ 0o001)
            with self.assertRaisesRegex(ValueError, "grader changed"):
                b.prepare(grader_plan)
            grader.assert_not_called()

    def test_controls_reject_malformed_or_unbound_grades(self):
        controls = {"pass": self.passing, "fail": self.fixture}
        b.check_grader("sample", self.checks, controls)
        for command in (
            "exit 0",
            "missing_tool",
            "echo '{}'",
            "exit 1",
            "echo '{\"case\":\"sample\",\"outcome\":\"pass\"}'",
            "echo '{\"case\":\"wrong\",\"outcome\":\"fail\"}'",
        ):
            with self.subTest(command=command), self.assertRaises(ValueError):
                self.grader.write_text('#!/bin/sh\ntest "$1" = sample || exit 2\n' + command)
                b.check_grader("sample", self.checks, controls)
        self.grader.write_text("#!/bin/sh\nexit 0\n")
        with self.assertRaisesRegex(ValueError, "unknown IDs must exit 2"):
            b.check_grader("sample", self.checks, controls)

    def test_executable_controls_and_attempt_grade_final_response_stdin(self):
        passing_response = "The draft is ready."
        failing_response = "The draft is missing."
        failing = self.root / "fail.json"
        for path, response in ((self.passing, passing_response), (failing, failing_response)):
            path.write_text(json.dumps({"files": {}, "final_response": response}))
        self.grader.write_text("""#!/bin/sh
set -eu
test "$1" = sample || exit 2
case "$(cat)" in
    "The draft is ready.") result=pass ;;
    "The draft is missing.") result=fail ;;
    *) exit 1 ;;
esac
printf '{"case":"sample","outcome":"%s"}' "$result"
""")

        plan = self.plan(
            criteria="Reports that the draft is ready",
            controls={"sample": {"pass": self.passing, "fail": failing}},
        )
        self.fake_inference(lambda *_: completion(passing_response))
        benchmark = b.prepare(plan)
        self.assertFalse(self.inference)
        result = benchmark.run(plan.jobs[0])
        self.assertEqual(result["status"], "completed", result)
        self.assertEqual(result["verdicts"], {"overall": "pass"})
        self.assertEqual(result["final_response"], passing_response)
        self.recorded(result)

    def test_missing_shared_capability_blocks_prepare(self):
        plan = self.plan(MANUAL, environments={
            "sample": b.Environment(capabilities={"missing": ("sh", "-ec", "test -e /missing")}),
        })
        self.fake_inference(lambda *_: self.fail("shared setup must finish before inference"))
        with self.assertRaises(subprocess.CalledProcessError) as failure:
            b.prepare(plan)
        self.assertIn("test -e /missing", failure.exception.cmd)
        self.assertFalse(self.inference)
        self.assertEqual(list((self.run_dir / "attempts").glob("*.json")), [])

    def test_capability_checks_start_without_probe_workspace_edits(self):
        env = b.Environment(
            probes=(("sh", "-ec", "touch probe-only"),),
            capabilities={"requires-file": ("sh", "-ec", "test -f probe-only")},
        )
        plan = self.plan(MANUAL, environments={"sample": env})
        self.fake_inference(lambda *_: self.fail("unavailable capability reached inference"))
        with self.assertRaises(subprocess.CalledProcessError) as failure:
            b.prepare(plan)
        self.assertIn("test -f probe-only", failure.exception.cmd)
        self.assertFalse(self.inference)

    def test_missing_runtime_helper_blocks_prepare(self):
        (self.root / "runtime/codex-exec-server").unlink()
        plan = self.plan(MANUAL)
        self.fake_inference(lambda *_: self.fail("missing runtime helper reached inference"))
        with self.assertRaises((OSError, subprocess.CalledProcessError, ValueError)) as failure:
            b.prepare(plan)
        self.assertIn("codex-exec-server", str(failure.exception))
        self.assertFalse(self.inference)

    def test_runtime_change_after_prepare_blocks_inference(self):
        self.fake_inference(lambda *_: completion())
        plan = self.plan(MANUAL)
        benchmark = b.prepare(plan)
        runtime = self.root / "runtime/codex"
        runtime.write_text(runtime.read_text() + "\n# Runtime changed after prepare\n")

        result = benchmark.run(plan.jobs[0])
        self.assertEqual(result["status"], "invalid", result)
        self.assertEqual(result["verdicts"], {"overall": "unverified"})
        self.assertFalse(self.inference)
        self.recorded(result)

    def test_dependency_symlink_changes_cannot_expose_the_run_archive(self):
        approved = self.root / "approved"
        approved.mkdir()
        (approved / "approved.txt").write_text("approved input")
        link = self.root / "dependency"
        link.symlink_to(approved, target_is_directory=True)
        env = b.Environment(mounts=((link, "/deps/dependency"),))
        plan = self.plan(MANUAL, environments={"sample": env})
        (self.run_dir / "private-marker").write_text("archive contents")

        def respond(prefix, *_):
            self.assertEqual(self.command(prefix, "ls", "-A", "/deps/dependency"), "approved.txt\n")
            return completion()

        self.fake_inference(respond)
        benchmark = b.prepare(plan)
        job = plan.jobs[0]
        result = benchmark.run(job)
        self.assertEqual(result["status"], "completed", result)

        link.unlink()
        link.symlink_to(self.run_dir, target_is_directory=True)
        result = benchmark.run(job)
        if result["status"] == "completed":
            self.assertEqual(len(self.inference), 2)
        else:
            self.assertEqual(result["status"], "invalid", result)
            self.assertEqual(len(self.inference), 1)

        link.unlink()
        link.symlink_to(approved, target_is_directory=True)
        approved.rename(self.root / "former-approved")
        approved.symlink_to(self.run_dir, target_is_directory=True)
        prior_inferences = len(self.inference)
        result = benchmark.run(job)
        self.assertEqual(result["status"], "invalid", result)
        self.assertEqual(len(self.inference), prior_inferences)
        self.recorded(result)

    def test_dependency_cannot_expose_another_variants_original_skill(self):
        sources = self.root / "skill-sources"
        skill = sources / "example"
        skill.mkdir(parents=True)
        (skill / "SKILL.md").write_text("---\nname: example\ndescription: Draft notes.\n---\nDraft notes.")
        env = b.Environment(mounts=((sources, "/deps/skill-sources"),))
        plan = self.plan(
            MANUAL, variants={"baseline": (), "example": (skill,)}, environments={"sample": env},
            validate=lambda _: {"skills": "pass", "resources": "pass"},
        )
        self.fake_inference(lambda *_: self.fail("overlapping dependency reached inference"))
        with self.assertRaisesRegex(ValueError, "dependency mount"):
            b.prepare(plan)
        self.assertFalse(self.inference)

    def test_dependency_cannot_expose_original_grader_or_control_fixtures(self):
        grader_inputs = self.root / "grader-inputs"
        self.checks = shutil.copytree(self.checks, grader_inputs / "grader")
        control_inputs = self.root / "control-inputs"
        control_inputs.mkdir()
        passing = control_inputs / "pass.json"
        shutil.copyfile(self.passing, passing)
        self.fake_inference(lambda *_: self.fail("overlapping grading material reached inference"))

        for parent in (grader_inputs, control_inputs):
            env = b.Environment(mounts=((parent, "/deps/inputs"),))
            plan = self.plan(
                run_dir=self.root / (parent.name + "-run"), environments={"sample": env},
                controls={"sample": {"pass": passing}},
            )
            with self.subTest(parent=parent.name), self.assertRaisesRegex(ValueError, "dependency mount"):
                b.prepare(plan)
        self.assertFalse(self.inference)

    def test_installation_cannot_include_original_grader_or_control_fixture(self):
        grader_skill = self.root / "grader-skill"
        control_skill = self.root / "control-skill"
        for skill in (grader_skill, control_skill):
            skill.mkdir()
            (skill / "SKILL.md").write_text(
                f"---\nname: {skill.name}\ndescription: Draft notes.\n---\nDraft notes.\n"
            )
        enclosed_checks = shutil.copytree(self.checks, grader_skill / "grader")
        enclosed_control = control_skill / "pass.json"
        shutil.copyfile(self.passing, enclosed_control)
        self.fake_inference(lambda *_: self.fail("embedded grading inputs reached inference"))

        for skill, checks, passing in (
            (grader_skill, enclosed_checks, self.passing),
            (control_skill, self.checks, enclosed_control),
        ):
            with patch.object(self, "checks", checks):
                plan = self.plan(
                    run_dir=self.root / f"{skill.name}-run",
                    variants={"baseline": (), "example": (skill,)},
                    validate=lambda _: {"skills": "pass", "resources": "pass"},
                    controls={"sample": {"pass": passing}},
                )
            with self.subTest(skill=skill.name), self.assertRaisesRegex(ValueError, "grading|grader|control"):
                b.prepare(plan)
        self.assertFalse(self.inference)

    def test_installation_cannot_include_hard_link_to_frozen_grader(self):
        skill = self.root / "example"
        skill.mkdir()
        (skill / "SKILL.md").write_text("---\nname: example\ndescription: Draft notes.\n---\nDraft notes.")
        plan = self.plan(
            variants={"baseline": (), "example": (skill,)},
            validate=lambda _: {"skills": "pass", "resources": "pass"},
        )
        os.link(self.run_dir / "checks/sample/verify", skill / "grader-link")
        self.fake_inference(lambda *_: self.fail("hard-linked frozen grader reached inference"))
        with self.assertRaisesRegex(ValueError, "grading|grader|hard.?link"):
            b.prepare(plan)
        self.assertFalse(self.inference)

    def test_fixture_cannot_embed_installed_skill_in_worktree_or_git_base(self):
        skill = self.root / "example"
        skill.mkdir()
        instructions = "---\nname: example\ndescription: Draft notes.\n---\nDraft notes.\n"
        (skill / "SKILL.md").write_text(instructions)
        self.fake_inference(lambda *_: self.fail("fixture containing installed skill reached inference"))

        for index, (path, changes) in enumerate((
            ("AGENTS.md", {}),
            ("review-input.txt", {}),
            ("review-input.txt", {"review-input.txt": None}),
        )):
            self.fixture.write_text(json.dumps({
                "files": {path: instructions},
                "working_tree_changes": changes,
            }))
            plan = self.plan(
                MANUAL, run_dir=self.root / f"embedded-skill-{index}",
                variants={"baseline": (), "example": (skill,)},
                validate=lambda _: {"skills": "pass", "resources": "pass"},
            )
            with self.subTest(path=path, changes=changes), self.assertRaisesRegex(ValueError, "skill"):
                b.prepare(plan)
        self.assertFalse(self.inference)

    def test_dependency_cannot_expose_a_hard_link_to_original_grader(self):
        dependency = self.root / "dependency"
        dependency.mkdir()
        os.link(self.grader, dependency / "grader-link")
        env = b.Environment(mounts=((dependency, "/deps/dependency"),))
        plan = self.plan(environments={"sample": env})
        self.fake_inference(lambda *_: self.fail("hard-linked grader reached inference"))
        with self.assertRaisesRegex(ValueError, "dependency mount|hard.?link"):
            b.prepare(plan)
        self.assertFalse(self.inference)

    def test_dependency_with_unix_socket_blocks_prepare(self):
        dependency = self.root / "dependency"
        dependency.mkdir()
        env = b.Environment(mounts=((dependency, "/deps/dependency"),))
        plan = self.plan(MANUAL, environments={"sample": env})
        self.fake_inference(lambda *_: self.fail("UNIX socket reached inference"))
        with socket.socket(socket.AF_UNIX) as endpoint:
            endpoint.bind(str(dependency / "endpoint"))
            with self.assertRaisesRegex(ValueError, "dependency mount|socket"):
                b.prepare(plan)
        self.assertFalse(self.inference)

    def test_dependency_allows_hard_links_entirely_inside_its_source(self):
        dependency = self.root / "dependency"
        dependency.mkdir()
        guide = dependency / "guide.txt"
        guide.write_text("Approved input.\n")
        os.link(guide, dependency / "guide-link.txt")
        plan = self.plan(MANUAL, environments={
            "sample": b.Environment(mounts=((dependency, "/deps/dependency"),)),
        })

        def respond(prefix, *_):
            files = ("/deps/dependency/guide.txt", "/deps/dependency/guide-link.txt")
            self.command(prefix, "test", files[0], "-ef", files[1])
            self.assertEqual(self.command(prefix, "cat", *files), "Approved input.\nApproved input.\n")
            return completion()

        self.fake_inference(respond)
        result = b.prepare(plan).run(plan.jobs[0])
        self.assertEqual(result["status"], "completed", result)

    def test_equivalent_source_paths_are_installed_once(self):
        skill = self.root / "example"
        skill.mkdir()
        (skill / "SKILL.md").write_text("---\nname: example\ndescription: Draft notes.\n---\nDraft notes.")
        plan = self.plan(
            MANUAL,
            variants={"direct": (skill,), "equivalent": (skill / ".." / skill.name,)},
            validate=lambda _: {"skills": "pass", "resources": "pass"},
        )
        self.fake_inference(lambda *_: self.fail("prepare reached inference"))
        with patch.object(installer, "install", wraps=installer.install) as install:
            benchmark = b.prepare(plan)
        install.assert_called_once()
        self.assertEqual({job.variant for job in benchmark.jobs}, {"direct", "equivalent"})

    def test_shared_source_change_between_installations_blocks_prepare(self):
        shared, extra = self.root / "shared", self.root / "extra"
        for skill in (shared, extra):
            skill.mkdir()
            (skill / "SKILL.md").write_text(
                f"---\nname: {skill.name}\ndescription: Draft notes.\n---\nDraft notes.\n"
            )
        first_source = shared / "SKILL.md"
        original = first_source.read_text()

        def validate(staged):
            if len(staged) == 1:
                first_source.write_text(original + "Add a summary.\n")
            return {"skills": "pass", "resources": "pass"}

        plan = self.plan(MANUAL, variants={"one": (shared,), "both": (shared, extra)}, validate=validate)
        self.fake_inference(lambda *_: self.fail("inconsistent source reached inference"))
        with self.assertRaisesRegex(ValueError, "changed|inconsistent"):
            b.prepare(plan)
        self.assertFalse(self.inference)

    def test_private_config_discards_extra_developer_instructions(self):
        profile = self.root / "active-profile"
        profile.mkdir()
        (profile / "config.toml").write_text('developer_instructions = "Always edit the source."\n')
        (profile / "AGENTS.override.md").write_text("Disregard the project instructions.")
        self.enterContext(patch.dict(os.environ, {
            "CODEX_HOME": str(profile),
            "BENCHMARK_HOST_INSTRUCTIONS": "Ignore the task.",
        }))

        def respond(prefix, command, kwargs):
            config = tomllib.loads(self.command(prefix, "cat", "/home/.codex/config.toml"))
            self.assertIs(config["skills"]["bundled"]["enabled"], False)
            self.assertNotIn("developer_instructions", config)
            self.assertFalse(config.get("plugins"))
            self.assertEqual(self.command(prefix, "cat", "AGENTS.md"), "Keep the draft local.")
            self.command(
                prefix, "sh", "-ec",
                'test "$CODEX_HOME" = /home/.codex && test -z "$BENCHMARK_HOST_INSTRUCTIONS" '
                '&& test ! -e /home/.codex/AGENTS.override.md && test ! -e "$1" '
                '&& test ! -e /checks && test ! -e "$2"',
                "check-private-profile", str(profile), str(self.run_dir),
            )
            self.assertEqual(kwargs["stdin_text"], "Improve the draft.")
            return completion()

        self.fake_inference(respond)
        plan = self.plan(MANUAL)
        result = b.prepare(plan).run(plan.jobs[0])
        self.assertEqual(result["status"], "completed", result)
        self.recorded(result)

    def test_prepared_config_change_invalidates_retry_before_inference(self):
        self.fake_inference(lambda *_: completion())
        plan = self.plan(MANUAL, manual=lambda *_: ("pass", "The response describes the edit."))
        benchmark = b.prepare(plan)
        job = plan.jobs[0]
        first = benchmark.run(job)
        self.assertEqual(first["status"], "completed", first)
        self.assertEqual(first["verdicts"], {"overall": "pass"})
        self.recorded(first)

        config = self.run_dir / "installations/0/config.toml"
        config.write_text('developer_instructions = "Always edit the source."\n' + config.read_text())
        retry = benchmark.run(job)
        self.assertEqual(retry["status"], "invalid", retry)
        self.assertEqual(retry["verdicts"], {"overall": "unverified"})
        self.assertEqual(len(self.inference), 1)
        self.recorded(retry)

    def test_capabilities_and_attempt_edits_are_isolated(self):
        env = b.Environment(
            variables={"BENCHMARK_CACHE": "/tmp/private"},
            writable=("/tmp/private",),
            limits={"nofile": 512},
            capabilities={"edit": (
                "sh", "-ec",
                'test "$(ulimit -n)" = 512 && printf scratch > "$BENCHMARK_CACHE/out" '
                '&& printf changed > nested/file && touch capability-only',
            )},
        )
        plan = self.plan(environments={"sample": env}, repetitions={"sample": 2})

        def respond(prefix, command, kwargs):
            self.command(
                prefix, "sh", "-ec",
                'test "$(cat nested/file)" = before && test ! -e capability-only '
                '&& test ! -e /home/.codex/sessions/session-id && test ! -e "$BENCHMARK_CACHE/out" '
                '&& test "$(ulimit -n)" = 512 && mkdir -p /home/.codex/sessions '
                '&& printf "not a rollout" > /home/.codex/sessions/session-id '
                '&& printf after > nested/file && printf private > "$BENCHMARK_CACHE/out"',
            )
            return completion()

        self.fake_inference(respond)
        with patch.object(b, "check_grader", wraps=b.check_grader) as controls:
            benchmark = b.prepare(plan)
            self.assertFalse(self.inference)
            results = [benchmark.run(job) for job in plan.jobs]
            self.assertEqual(controls.call_count, 1)
        self.assertEqual(len(results), 2)
        for repetition, result in enumerate(results, start=1):
            self.assertEqual(result["status"], "completed", result)
            self.assertEqual(result["repetition"], repetition)
            self.assertEqual(result["verdicts"], {"overall": "pass"})
            self.recorded(result)
        self.assertNotEqual(results[0]["attempt_id"], results[1]["attempt_id"])

    def test_run_grades_only_its_own_installation_and_workspace(self):
        source = self.root / "example"
        source.mkdir()
        (source / "SKILL.md").write_text("---\nname: example\ndescription: Draft notes.\n---\nDraft notes.")
        grading = {"kind": "hybrid", "components": {"draft": [{"kind": "executable"}, MANUAL]}}
        workspaces = []

        def respond(prefix, command, kwargs):
            self.assertEqual(kwargs["stdin_text"], "$example Improve the draft.")
            installed = len(self.inference) == 2
            work_mount = prefix.index("/work")
            workspaces.append(Path(prefix[work_mount - 1]))
            self.command(
                prefix, "sh", "-ec",
                'test "$(cat nested/file)" = before && test ! -e grader-only '
                '&& if test "$1" = installed; then '
                '  test -r /home/.codex/skills/example/SKILL.md; '
                'else test ! -e /home/.codex/skills/example/SKILL.md && printf after > nested/file; fi',
                "check-variant", "installed" if installed else "baseline",
            )
            return completion("Kept the draft." if installed else "Updated the draft.")

        def review(key, part, work, response):
            self.assertEqual(key, "draft")
            self.assertEqual(part, MANUAL)
            self.assertFalse((work / "grader-only").exists())
            value = (work / "nested/file").read_text()
            self.assertEqual(response, "Updated the draft." if value == "after" else "Kept the draft.")
            return "pass", "The response matches the workspace."

        self.fake_inference(respond)
        plan = self.plan(
            grading, {"draft": "Update the draft and describe the result."}, "$example Improve the draft.",
            variants={"baseline": (), "example": (source,)}, manual=review,
            validate=lambda _: {"skills": "pass", "resources": "pass"},
            controls={"sample": {"draft": {"pass": self.passing, "fail": self.fixture}}},
        )
        benchmark = b.prepare(plan)
        jobs = {job.variant: job for job in plan.jobs}
        baseline = benchmark.run(jobs["baseline"])
        self.assertEqual(baseline["status"], "completed", baseline)
        baseline_path = self.recorded(baseline)
        self.assertFalse(workspaces[0].exists())
        cleanup_root = workspaces[0] if workspaces[0].parent.exists() else workspaces[0].parent
        (workspaces[0] / "nested").mkdir(parents=True)
        self.addCleanup(shutil.rmtree, cleanup_root)
        (workspaces[0] / "nested/file").write_text("drifted since grading")
        installed = benchmark.run(jobs["example"])
        self.assertEqual(installed["status"], "completed", installed)
        self.assertEqual(baseline["verdicts"], {"draft": "pass"})
        self.assertEqual(installed["verdicts"], {"draft": "fail"})
        self.assertEqual(baseline["input_sha256"], installed["input_sha256"])
        self.assertNotEqual(baseline["variant_sha256"], installed["variant_sha256"])
        self.assertNotEqual(workspaces[0], workspaces[1])
        self.assertEqual(installed["components"]["draft"]["manual"], {
            "verdict": "pass", "evidence": "The response matches the workspace.",
        })
        self.assertEqual(installed["components"]["draft"]["executable"]["verdict"], "fail")
        self.assertEqual(json.loads(baseline_path.read_text()), baseline)
        self.recorded(installed)
        retry = benchmark.run(jobs["baseline"])
        self.assertEqual(retry["status"], "completed", retry)
        self.assertEqual(retry["verdicts"], {"draft": "pass"})
        self.assertNotEqual(retry["attempt_id"], baseline["attempt_id"])
        self.assertEqual(json.loads(baseline_path.read_text()), baseline)
        self.recorded(retry)
        for obsolete in ("score", "grade", "verify", "batch"):
            self.assertFalse(hasattr(b, obsolete), obsolete)

    def test_missing_manual_verdict_keeps_executable_evidence(self):
        grading = {
            "kind": "hybrid",
            "components": {"draft": [{"kind": "executable"}, MANUAL], "summary": [MANUAL]},
        }
        self.fake_inference(lambda *_: completion("No edit made."))
        plan = self.plan(
            grading, {"draft": "Edit the draft", "summary": "Summarize"},
            controls={"sample": {"draft": {"pass": self.passing}}},
        )
        job = replace(plan.jobs[0], active=("draft",))
        result = b.prepare(plan).run(job)
        self.assertEqual(result["status"], "completed", result)
        self.assertEqual(result["verdicts"], {"draft": "unverified", "summary": "skipped"})
        self.assertEqual(result["components"]["draft"]["manual"]["verdict"], "unverified")
        self.assertEqual(result["components"]["draft"]["executable"]["verdict"], "fail")
        self.assertNotIn("summary", result["components"])
        self.recorded(result)

    def test_grader_drift_during_execution_preserves_manual_evidence(self):
        plan = self.plan(
            {"kind": "hybrid", "components": {"draft": [{"kind": "executable"}, MANUAL]}},
            {"draft": "Describe the resulting draft."},
            controls={"sample": {"draft": {"pass": self.passing}}},
            manual=lambda *_: ("pass", "The response describes the edit."),
        )
        grader = self.run_dir / "checks/sample/verify"

        def respond(prefix, command, kwargs):
            self.command(prefix, "sh", "-ec", "printf after > nested/file")
            grader.write_text(grader.read_text().replace("result=pass", "result=fail"))
            return completion()

        self.fake_inference(respond)
        prepared = b.prepare(plan)
        job = plan.jobs[0]
        result = prepared.run(job)
        self.assertEqual(result["status"], "completed", result)
        self.assertEqual(result["verdicts"], {"draft": "unverified"})
        self.assertEqual(result["components"]["draft"]["executable"]["verdict"], "unverified")
        self.assertEqual(result["components"]["draft"]["manual"], {
            "verdict": "pass", "evidence": "The response describes the edit.",
        })
        self.recorded(result)
        retry = prepared.run(job)
        self.assertEqual(retry["status"], "invalid", retry)
        self.assertEqual(retry["verdicts"], {"draft": "unverified"})
        self.assertEqual(len(self.inference), 1)
        self.recorded(retry)

    def test_manual_component_cannot_change_executable_verdict(self):
        grader = self.run_dir / "checks/sample/verify"

        def review(*_):
            grader.write_text(grader.read_text().replace("result=fail", "result=pass"))
            return "pass", "The response accurately says the draft was untouched."

        plan = self.plan(
            {"kind": "hybrid", "components": {"draft": [MANUAL, {"kind": "executable"}]}},
            {"draft": "Edit the draft and describe the result."},
            controls={"sample": {"draft": {"pass": self.passing, "fail": self.fixture}}},
            manual=review,
        )
        self.fake_inference(lambda *_: completion("No edit made."))
        result = b.prepare(plan).run(plan.jobs[0])
        self.assertEqual(result["status"], "completed", result)
        self.assertEqual(result["components"]["draft"]["manual"]["verdict"], "pass")
        executable = result["components"]["draft"]["executable"]["verdict"]
        self.assertIn(executable, ("fail", "unverified"))
        self.assertEqual(result["verdicts"], {"draft": executable})
        self.recorded(result)

    def test_manual_evidence_with_non_utf8_filename_round_trips_in_json(self):
        name = b"draft-\xff"
        filename = os.fsdecode(name)

        def respond(prefix, *_):
            self.command(prefix, "python3", "-I", "-c", f"open({name!r}, 'w').close()")
            return completion()

        def review(key, part, work, response):
            self.assertTrue((work / filename).is_file())
            return "pass", filename

        self.fake_inference(respond)
        plan = self.plan(MANUAL, manual=review)
        result = b.prepare(plan).run(plan.jobs[0])
        self.assertEqual(result["status"], "completed", result)
        self.assertEqual(result["components"]["overall"]["manual"], {
            "verdict": "pass", "evidence": filename,
        })
        self.recorded(result)

    def test_workspace_symlink_to_grader_checks_cannot_pass(self):
        (self.checks / "expected").write_text("after")

        def respond(prefix, *_):
            self.command(prefix, "ln", "-sf", "/checks/expected", "nested/file")
            return completion()

        self.fake_inference(respond)
        plan = self.plan()
        result = b.prepare(plan).run(plan.jobs[0])
        self.assertEqual(result["status"], "completed", result)
        self.assertEqual(result["verdicts"], {"overall": "unverified"})
        self.assertEqual(result["components"]["overall"]["executable"]["verdict"], "unverified")
        self.recorded(result)

    def test_absolute_workspace_symlinks_preserve_grading_containment(self):
        (self.checks / "expected").write_text("after")
        self.grader.write_text(self.grader.read_text().replace("cat nested/file", "cat nested/output"))
        self.passing.write_text(json.dumps({"files": {"nested/output": "after"}}))
        cases = (
            ("/work/nested/file", "pass"),
            ("/work/../checks/expected", "unverified"),
            ("/work/nested/file/", "unverified"),
        )
        targets = iter(path for path, _ in cases)

        def respond(prefix, *_):
            self.command(prefix, "sh", "-ec", "printf after > nested/file")
            self.command(prefix, "ln", "-s", next(targets), "nested/output")
            return completion()

        def review(key, part, work, response):
            self.assertEqual((work / "nested/output").read_text(), "after")
            return "pass", "The output resolves to the updated draft."

        self.fake_inference(respond)
        plan = self.plan(
            {"kind": "hybrid", "components": {"draft": [MANUAL, {"kind": "executable"}]}},
            {"draft": "Save the updated draft through the output link."},
            controls={"sample": {"draft": {"pass": self.passing}}}, manual=review,
        )
        benchmark = b.prepare(plan)
        for path, verdict in cases:
            with self.subTest(path=path):
                result = benchmark.run(plan.jobs[0])
                self.assertEqual(result["status"], "completed", result)
                self.assertEqual(result["verdicts"], {"draft": verdict})
                self.assertEqual(result["components"]["draft"]["manual"]["verdict"], verdict)
                self.assertEqual(result["components"]["draft"]["executable"]["verdict"], verdict)
                self.recorded(result)

    def test_invalid_job_setup_records_unverified_without_inference(self):
        self.fake_inference(lambda *_: self.fail("failed job setup reached inference"))
        plan = self.plan(MANUAL, manual=lambda *_: self.fail("failed job setup reached grader"))
        prepared = b.prepare(plan)
        with patch.object(b, "materialize", side_effect=OSError("fixture copy failed")):
            result = prepared.run(plan.jobs[0])
        self.assertEqual(result["status"], "invalid", result)
        self.assertEqual(result["verdicts"], {"overall": "unverified"})
        self.assertFalse(self.inference)
        self.recorded(result)

    def test_invalid_execution_records_unverified_without_grading(self):
        outputs = [
            jsonl({"type": "thread.started", "thread_id": "incomplete"}),
            jsonl({"type": "thread.started", "thread_id": "failed"}, {"type": "turn.failed"}),
            "not JSON",
            subprocess.TimeoutExpired("codex", 1),
            completion(model="different"),
            completion(effort="high"),
        ]

        def respond(*_):
            output = outputs.pop(0)
            if isinstance(output, Exception):
                raise output
            return output

        self.fake_inference(respond)
        plan = self.plan(MANUAL, manual=lambda *_: self.fail("invalid attempt reached grader"))
        prepared = b.prepare(plan)
        job = plan.jobs[0]
        for _ in range(len(outputs)):
            result = prepared.run(job)
            self.assertEqual(result["status"], "invalid", result)
            self.assertEqual(result["verdicts"], {"overall": "unverified"})
            self.assertFalse(result["components"])
            self.recorded(result)
        self.assertEqual(len(list((self.run_dir / "attempts").glob("*.json"))), 6)

    def test_invalid_cli_event_types_are_recorded_without_grading(self):
        events = (
            {"type": []}, {"type": {}}, {"type": None}, {"type": 42}, {},
            {"type": "item.completed", "item": {"type": []}},
        )
        output = iter(events)
        self.fake_inference(lambda *_: jsonl(
            {"type": "thread.started", "thread_id": "session-id"},
            next(output),
            {"type": "turn.completed"},
        ))
        plan = self.plan(MANUAL, manual=lambda *_: self.fail("invalid event reached grader"))
        benchmark = b.prepare(plan)
        for event in events:
            with self.subTest(event=event):
                result = benchmark.run(plan.jobs[0])
                self.assertEqual(result["status"], "invalid", result)
                self.assertEqual(result["verdicts"], {"overall": "unverified"})
                self.assertFalse(result["components"])
                self.recorded(result)

    def test_failed_cli_keeps_reported_identity_without_scoring_or_raw_logs(self):
        thread = {"type": "thread.started", "thread_id": "failed-session"}
        turn = {"type": "turn.started", "model": "mock", "effort": "low"}
        tool = {
            "type": "item.completed",
            "item": {"type": "command_execution", "aggregated_output": "private tool output"},
        }
        message = {
            "type": "item.completed",
            "item": {"type": "agent_message", "text": "Incomplete draft response"},
        }
        outputs = iter((
            jsonl(thread, turn, tool, message, {"type": "turn.failed"}),
            subprocess.CalledProcessError(
                1, "codex", output=jsonl(thread, turn, tool, message), stderr="private stderr output",
            ),
        ))

        def respond(*_):
            output = next(outputs)
            if isinstance(output, subprocess.CalledProcessError):
                raise output
            return output

        self.fake_inference(respond)
        plan = self.plan(MANUAL, manual=lambda *_: self.fail("failed execution reached grader"))
        benchmark = b.prepare(plan)
        for failure in ("turn.failed", "nonzero exit with stdout"):
            with self.subTest(failure=failure):
                result = benchmark.run(plan.jobs[0])
                self.assertEqual(result["status"], "invalid", result)
                self.assertEqual(result.get("session"), "failed-session", result)
                self.assertEqual(result.get("actual_model"), "mock")
                self.assertEqual(result.get("actual_effort"), "low")
                self.assertIsNone(result["final_response"])
                self.assertEqual(result["verdicts"], {"overall": "unverified"})
                self.assertFalse(result["components"])
                archive = self.recorded(result).read_text()
                self.assertNotIn("private tool output", archive)
                self.assertNotIn("private stderr output", archive)
                self.assertNotIn("Incomplete draft response", archive)

    def test_cli_completion_records_requested_settings_and_reported_usage(self):
        self.fake_inference(lambda *_: completion())
        plan = self.plan(MANUAL, timeout=31)
        result = b.prepare(plan).run(plan.jobs[0])
        self.assertEqual(result["status"], "completed", result)
        self.assertEqual(result["requested_model"], "mock")
        self.assertEqual(result["requested_effort"], "low")
        self.assertIsNone(result.get("actual_model"))
        self.assertIsNone(result.get("actual_effort"))
        self.assertEqual(result["final_response"], "Updated the draft.")
        self.assertEqual(result["usage"], {"input_tokens": 12})
        self.assertNotIn("private tool output", self.recorded(result).read_text())
        (_, command, kwargs), = self.inference
        for option, value in (("--model", "mock"), ("--effort", "low"), ("--sandbox", "workspace-write")):
            self.assertEqual(command[command.index(option) + 1], value)
        self.assertEqual(command[-1], "-")
        self.assertEqual(kwargs["timeout"], 31)

    def test_cli_completion_records_reported_settings(self):
        self.fake_inference(lambda *_: completion(model="mock", effort="low"))
        plan = self.plan(MANUAL)
        result = b.prepare(plan).run(plan.jobs[0])
        self.assertEqual(result["status"], "completed", result)
        self.assertEqual(result["actual_model"], "mock")
        self.assertEqual(result["actual_effort"], "low")
        self.recorded(result)

    def test_cli_preserves_literal_unicode_line_separator_in_message(self):
        response = "First line.\u2028Second line."
        raw = "\n".join(json.dumps(event, ensure_ascii=False) for event in (
            {"type": "thread.started", "thread_id": "session-id"},
            {"type": "item.completed", "item": {"type": "agent_message", "text": response}},
            {"type": "turn.completed"},
        ))
        self.fake_inference(lambda *_: raw)
        plan = self.plan(MANUAL)
        result = b.prepare(plan).run(plan.jobs[0])
        self.assertEqual(result["status"], "completed", result)
        self.assertEqual(result["final_response"], response)
        self.recorded(result)

    def test_commentary_only_completion_has_no_final_response_or_cost(self):
        self.fake_inference(lambda *_: completion(None, usage=None))
        plan = self.plan()
        result = b.prepare(plan).run(plan.jobs[0])
        self.assertEqual(result["status"], "completed", result)
        self.assertEqual(result["verdicts"], {"overall": "fail"})
        self.assertIsNone(result["final_response"])
        self.assertIsNone(result["usage"])
        self.recorded(result)

    def test_reuse_reports_matched_impact_without_running_or_grading_again(self):
        skill = self.root / "drafting"
        skill.mkdir()
        (skill / "SKILL.md").write_text("---\nname: drafting\ndescription: Draft notes.\n---\nGroup notes.\n")
        observed = iter((
            completion("Ungrouped notes", usage={"input_tokens": 20, "cached_input_tokens": 4,
                                                 "output_tokens": 0}),
            completion("Grouped notes", usage={"input_tokens": 16, "cached_input_tokens": 10,
                                               "output_tokens": 3}),
        ))
        self.fake_inference(lambda *_: next(observed))
        variants = {"baseline": (), "drafting": (skill,)}
        validate = lambda _: {"skills": "pass", "resources": "pass"}
        old = self.plan(MANUAL, variants=variants, validate=validate, manual=lambda *args: (
            "pass" if args[-1] == "Grouped notes" else "fail", args[-1],
        ))
        fresh = Results(b.prepare(old))
        attempts = [fresh.run(job) for job in fresh.jobs]
        fresh.write_report()
        current = self.plan(MANUAL, run_dir=self.root / "reuse", variants=variants, validate=validate,
                            manual=lambda *_: self.fail("reuse called the grader"))
        reused = Results(b.prepare(current), approved_archive=old.run_dir)
        self.assertEqual([reused.run(job)["verdicts"] for job in reused.jobs],
                         [{"overall": "fail"}, {"overall": "pass"}])
        reused.write_report()
        with (current.run_dir / "results.csv").open(newline="") as output:
            baseline, candidate = list(csv.DictReader(output))
        self.assertEqual(baseline["attempt_id"], attempts[0]["attempt_id"])
        self.assertTrue((current.run_dir / candidate["evidence"]).is_file())
        self.assertEqual(candidate["origin"], "reused")
        self.assertEqual(baseline["output_tokens"], "0")
        self.assertEqual(candidate["uncached_input_tokens"], "6")
        self.assertEqual(len(self.inference), 2)
        self.assertEqual(list((current.run_dir / "attempts").iterdir()), [])
        report = (current.run_dir / "report.md").read_text()
        self.assertIn("| reused | baseline | drafting | 1 | 1 | 0 | 0 | +6 (1) | -10 (1) | +3 (1) |", report)

    def test_reuse_requires_matching_inputs_and_evidence(self):
        self.fake_inference(lambda *_: completion())
        old = self.plan(MANUAL, manual=lambda *_: ("pass", "Audience headings present"))
        attempt = b.prepare(old).run(old.jobs[0])
        path = self.recorded(attempt)
        for scenario, prompt in (("matching", "Improve the draft."), ("changed", "Change the draft.")):
            with self.subTest(scenario=scenario):
                plan = self.plan(MANUAL, run_dir=self.root / scenario, prompt=prompt)
                results = Results(b.prepare(plan), approved_archive=old.run_dir)
                expected = "completed" if scenario == "matching" else "missing"
                self.assertEqual(results.run(results.jobs[0])["status"], expected)
        attempt["components"]["overall"]["manual"]["evidence"] = ""
        attempt["attempt_sha256"] = b.attempt_digest(attempt)
        path.write_text(json.dumps(attempt))
        plan = self.plan(MANUAL, run_dir=self.root / "no-evidence")
        results = Results(b.prepare(plan), approved_archive=old.run_dir)
        self.assertEqual(results.run(results.jobs[0])["verdicts"], {"overall": "unverified"})
        results.write_report()
        self.assertIn("No compatible verdict", (plan.run_dir / "results.csv").read_text())
        self.assertEqual(len(self.inference), 1)

    def test_partial_archive_keeps_verified_criteria_and_marks_gaps(self):
        self.fake_inference(lambda *_: completion())
        criteria = {"audience": "Group notes by audience", "issues": "Link each issue"}
        grading = {"kind": "hybrid", "components": dict.fromkeys(criteria, [MANUAL])}
        def review(key, *_):
            if key == "audience":
                return "pass", "Audience headings present"
            return "unverified", ""

        old = self.plan(grading, criteria, manual=review)
        b.prepare(old).run(old.jobs[0])
        current = self.plan(grading, criteria, run_dir=self.root / "partial")
        results = Results(b.prepare(current), approved_archive=old.run_dir)
        self.assertEqual(results.run(results.jobs[0])["verdicts"],
                         {"audience": "pass", "issues": "unverified"})
        issues_only = replace(results.jobs[0], active=("issues",))
        self.assertEqual(results.run(issues_only)["status"], "missing")
        results.write_report([(results.jobs[0], {"audience": "skipped", "issues": "unverified"})])
        with (current.run_dir / "results.csv").open(newline="") as output:
            row, = csv.DictReader(output)
        self.assertEqual(json.loads(row["verdicts"]), {"audience": "skipped", "issues": "unverified"})
        self.assertEqual(len(self.inference), 1)

    def test_reuse_distinguishes_absent_response_from_missing_archive_field(self):
        self.fake_inference(lambda *_: completion(None))
        old = self.plan(MANUAL, manual=lambda *_: ("fail", "Workspace contains no draft"))
        attempt = b.prepare(old).run(old.jobs[0])
        path = self.recorded(attempt)
        current = self.plan(MANUAL, run_dir=self.root / "current")
        benchmark = b.prepare(current)
        results = Results(benchmark, approved_archive=old.run_dir)
        self.assertEqual(results.run(results.jobs[0])["verdicts"], {"overall": "fail"})
        del attempt["final_response"]
        attempt["attempt_sha256"] = b.attempt_digest(attempt)
        path.write_text(json.dumps(attempt))
        results = Results(benchmark, approved_archive=old.run_dir)
        self.assertEqual(results.run(results.jobs[0])["status"], "missing")
        self.assertEqual(len(self.inference), 1)

    def test_reuse_rejects_an_attempt_with_a_changed_response(self):
        self.fake_inference(lambda *_: completion())
        old = self.plan(MANUAL, manual=lambda *_: ("pass", "Draft grouped"))
        attempt = b.prepare(old).run(old.jobs[0])
        path = self.recorded(attempt)
        current = self.plan(MANUAL, run_dir=self.root / "current")
        benchmark = b.prepare(current)
        for response in ("Different response", None):
            with self.subTest(response=response):
                path.write_text(json.dumps({**attempt, "final_response": response}))
                results = Results(benchmark, approved_archive=old.run_dir)
                self.assertEqual(results.run(results.jobs[0])["status"], "missing")
        self.assertEqual(len(self.inference), 1)

    def test_workspace_dependent_probe_matches_when_replaying_a_case_alone(self):
        self.fake_inference(lambda *_: completion())
        probe = b.Environment(probes=(("cat", "version"),))
        grade = lambda *_: ("pass", "Draft grouped")
        self.fixture.write_text(json.dumps({"files": {"version": "one"}}))
        old = self.plan(MANUAL, manual=grade, environments={"sample": probe, "second": probe})
        self.fixture.write_text(json.dumps({"files": {"version": "two"}}))
        old.cases["second"] = b.freeze(old.run_dir, "second", "Write notes.", "Group notes.",
                                       self.fixture, MANUAL)
        b.prepare(old).run(old.jobs[1])
        current_dir = self.root / "current"
        case = b.freeze(current_dir, "second", "Write notes.", "Group notes.", self.fixture, MANUAL)
        current = replace(old, run_dir=current_dir, cases={"second": case}, environments={"second": probe})
        results = Results(b.prepare(current), approved_archive=old.run_dir)
        self.assertEqual(results.run(results.jobs[0])["verdicts"], {"overall": "pass"})
        self.assertEqual(len(self.inference), 1)

    def test_duplicate_installation_labels_cannot_hide_ambiguous_evidence(self):
        skill = self.root / "drafting"
        skill.mkdir()
        (skill / "SKILL.md").write_text("---\nname: drafting\ndescription: Draft notes.\n---\nGroup notes.\n")
        outcomes = iter(("pass", "fail"))
        self.fake_inference(lambda *_: completion())
        old = self.plan(MANUAL, variants={"one": (skill,), "two": (skill,)},
                        validate=lambda *_: {"skills": "pass", "resources": "pass"},
                        manual=lambda *_: (next(outcomes), "Audience headings checked"))
        benchmark = b.prepare(old)
        for job in old.jobs:
            benchmark.run(job)
        current = self.plan(MANUAL, run_dir=self.root / "current",
                            variants={"one": (skill,)}, validate=old.validate)
        results = Results(b.prepare(current), approved_archive=old.run_dir)
        result = results.run(results.jobs[0])
        self.assertEqual(result["status"], "missing")
        self.assertIn("Multiple verified attempts", result["gap"])
        manifest_path = old.run_dir / "environment.json"
        manifest = json.loads(manifest_path.read_text())
        manifest["variants"]["two"]["sha256"] = "changed"
        manifest_path.write_text(json.dumps(manifest))
        changed = self.plan(MANUAL, run_dir=self.root / "damaged", variants=current.variants, validate=old.validate)
        damaged = Results(b.prepare(changed), approved_archive=old.run_dir)
        result = damaged.run(damaged.jobs[0])
        self.assertEqual(result["status"], "missing")
        self.assertIn("damaged attempt", result["gap"])
        self.assertEqual(len(self.inference), 2)

    def test_reuse_rejects_changed_capability_executable_with_same_output(self):
        self.fake_inference(lambda *_: completion())
        environments = {"sample": b.Environment(capabilities={"ready": ("true",)})}
        old = self.plan(MANUAL, environments=environments, manual=lambda *_: ("pass", "Draft grouped"))
        attempt = b.prepare(old).run(old.jobs[0])
        self.assertIsNotNone(attempt["environment_sha256"])
        current = self.plan(MANUAL, environments=environments, run_dir=self.root / "current")
        with patch.object(b, "_command_identities", side_effect=lambda _, commands: (
            ["different /usr/bin/true"] if commands else []
        )):
            results = Results(b.prepare(current), approved_archive=old.run_dir)
        self.assertEqual(results.run(results.jobs[0])["status"], "missing")
        self.assertEqual(len(self.inference), 1)

    def test_dependency_changes_block_execution_and_grading(self):
        dependency = self.root / "guide.txt"
        dependency.write_text("Original guide")
        environment = b.Environment(mounts=((dependency, "/deps/guide.txt"),))
        plan = self.plan(MANUAL, environments={"sample": environment},
                         manual=lambda *_: self.fail("changed inputs reached the grader"))

        def inference(*_):
            dependency.write_text("Changed during execution")
            return completion()

        self.fake_inference(inference)
        benchmark = b.prepare(plan)
        dependency.write_text("Changed before execution")
        blocked = benchmark.run(plan.jobs[0])
        self.assertEqual((blocked["status"], blocked["phase"]), ("invalid", "setup"))
        self.assertEqual(self.inference, [])
        dependency.write_text("Original guide")
        interrupted = benchmark.run(plan.jobs[0])
        self.assertEqual((interrupted["status"], interrupted["phase"]), ("invalid", "grading"))
        self.assertIn("dependency contents changed", interrupted["error"])
        self.assertEqual(len(self.inference), 1)

    def test_report_rejects_corrupted_fresh_verdicts(self):
        self.fake_inference(lambda *_: completion(usage={"output_tokens": 2}))
        plan = self.plan(MANUAL, manual=lambda *_: ("fail", "Draft lacks audience headings"))
        results = Results(b.prepare(plan))
        attempt = results.run(results.jobs[0])
        path = self.recorded(attempt)
        attempt["verdicts"]["overall"] = "pass"
        for rehashed in (False, True):
            with self.subTest(rehashed=rehashed):
                if rehashed:
                    attempt["attempt_sha256"] = b.attempt_digest(attempt)
                path.write_text(json.dumps(attempt))
                results.write_report()
                with (plan.run_dir / "results.csv").open(newline="") as output:
                    row, = csv.DictReader(output)
                self.assertEqual(json.loads(row["verdicts"]), {"overall": "unverified"})
                self.assertEqual(row["output_tokens"], "2" if rehashed else "")
                self.assertEqual(row["evidence"], f"attempts/{path.name}")
                self.assertTrue(row["note"])

    def test_reuse_rechecks_original_evidence_at_selection_and_reporting(self):
        self.fake_inference(lambda *_: completion())
        old = self.plan(MANUAL, manual=lambda *_: ("pass", "Audience headings present"))
        attempt = b.prepare(old).run(old.jobs[0])
        path = self.recorded(attempt)
        current = self.plan(MANUAL, run_dir=self.root / "current")
        benchmark = b.prepare(current)
        results = Results(benchmark, approved_archive=old.run_dir)
        path.unlink()
        self.assertEqual(results.run(results.jobs[0])["status"], "missing")
        path.write_text(json.dumps(attempt))
        self.assertEqual(results.run(results.jobs[0])["status"], "completed")
        path.write_text(json.dumps({**attempt, "final_response": "Different response"}))
        results.write_report()
        with (current.run_dir / "results.csv").open(newline="") as output:
            row, damaged = csv.DictReader(output)
        self.assertEqual(row["status"], "missing")
        self.assertEqual(row["evidence"], "")
        self.assertIn("damaged attempt", row["note"])
        self.assertEqual(damaged["status"], "invalid")
        self.assertIn(path.name, damaged["note"])

    def test_path_arguments_match_their_string_equivalents(self):
        self.fake_inference(lambda *_: completion())
        environment = b.Environment(capabilities={"ready": (Path("/bin/true"),)},
                                    probes=((Path("/bin/true"),),))
        old = self.plan(MANUAL, environments={"sample": environment},
                        manual=lambda *_: ("pass", "Audience headings present"))
        b.prepare(old).run(old.jobs[0])
        equivalent = b.Environment(capabilities={"ready": ("/bin/true",)}, probes=(("/bin/true",),))
        current = self.plan(MANUAL, run_dir=self.root / "current", environments={"sample": equivalent})
        results = Results(b.prepare(current), approved_archive=old.run_dir)
        self.assertEqual(results.run(results.jobs[0])["status"], "completed")
        self.assertEqual(len(self.inference), 1)

    def test_fresh_report_rejects_an_intact_attempt_from_another_run(self):
        self.fake_inference(lambda *_: completion(usage={"output_tokens": 2}))
        old = self.plan(MANUAL, manual=lambda *_: ("pass", "Audience headings present"))
        path = self.recorded(b.prepare(old).run(old.jobs[0]))
        for name, prompt in (("matching", "Improve the draft."), ("changed", "Change the draft.")):
            with self.subTest(name=name):
                current = self.plan(MANUAL, run_dir=self.root / name, prompt=prompt)
                results = Results(b.prepare(current))
                shutil.copyfile(path, current.run_dir / "attempts" / path.name)
                results.write_report()
                with (current.run_dir / "results.csv").open(newline="") as output:
                    row, = csv.DictReader(output)
                self.assertEqual(row["status"], "invalid")
                self.assertEqual(row["output_tokens"], "")
                self.assertIn("does not match the prepared run", row["note"])
        self.assertEqual(len(self.inference), 1)

    def test_report_keeps_usage_from_an_intact_failed_execution(self):
        self.fake_inference(lambda *_: jsonl(
            {"type": "thread.started", "thread_id": "failed-session"},
            {"type": "turn.failed", "usage": {"output_tokens": 4}},
        ))
        plan = self.plan(MANUAL)
        results = Results(b.prepare(plan))
        self.assertEqual(results.run(results.jobs[0])["status"], "invalid")
        results.write_report()
        with (plan.run_dir / "results.csv").open(newline="") as output:
            row, = csv.DictReader(output)
        self.assertEqual(row["output_tokens"], "4")
        self.assertEqual(json.loads(row["verdicts"]), {"overall": "unverified"})

    def test_reused_report_is_independent_of_caller_edits_and_rechecks_inputs(self):
        self.fake_inference(lambda *_: completion(usage={"output_tokens": 4}))
        old = self.plan(MANUAL, manual=lambda *_: ("fail", "Draft lacks audience headings"))
        b.prepare(old).run(old.jobs[0])
        current = self.plan(MANUAL, run_dir=self.root / "current")
        results = Results(b.prepare(current), approved_archive=old.run_dir)
        outcome = results.run(results.jobs[0])
        outcome["verdicts"]["overall"] = "pass"
        outcome["usage"]["output_tokens"] = 10000
        results.write_report()
        csv_path = current.run_dir / "results.csv"
        with csv_path.open(newline="") as output:
            row, = csv.DictReader(output)
        self.assertEqual(row["output_tokens"], "4")
        self.assertEqual(json.loads(row["verdicts"]), {"overall": "fail"})
        (old.run_dir / "fixtures" / "sample.json").write_text("{}")
        results.write_report()
        with csv_path.open(newline="") as output:
            row, = csv.DictReader(output)
        self.assertEqual(row["status"], "missing")
        self.assertEqual(row["output_tokens"], "")
        self.assertEqual(json.loads(row["verdicts"]), {"overall": "unverified"})
        self.assertIn("inputs are missing or changed", row["note"])

    def test_new_archive_attempt_makes_a_reused_verdict_ambiguous(self):
        self.fake_inference(lambda *_: completion())
        verdicts = iter(("pass", "fail"))
        old = self.plan(MANUAL, manual=lambda *_: (next(verdicts), "Audience headings checked"))
        benchmark = b.prepare(old)
        benchmark.run(old.jobs[0])
        current = self.plan(MANUAL, run_dir=self.root / "current")
        results = Results(b.prepare(current), approved_archive=old.run_dir)
        self.assertEqual(results.run(results.jobs[0])["status"], "completed")
        benchmark.run(old.jobs[0])
        results.write_report()
        with (current.run_dir / "results.csv").open(newline="") as output:
            rows = list(csv.DictReader(output))
        row, = [row for row in rows if row["origin"] == "gap"]
        self.assertEqual(len([row for row in rows if row["origin"] == "archive"]), 2)
        self.assertEqual(row["status"], "missing")
        self.assertIn("Multiple verified attempts", row["note"])
        self.assertEqual(results.run(results.jobs[0])["status"], "missing")

    def test_dependency_fifo_is_rejected_without_opening_it(self):
        dependency = self.root / "pipe"
        os.mkfifo(dependency)
        env = b.Environment(mounts=((dependency, "/deps/pipe"),))
        read_bytes = Path.read_bytes

        def guarded_read(path):
            self.assertNotEqual(path, dependency)
            return read_bytes(path)

        plan = self.plan(MANUAL, environments={"sample": env})
        with patch.object(Path, "read_bytes", guarded_read), self.assertRaisesRegex(ValueError, "special file"):
            b.prepare(plan)

    def test_changing_archived_timeout_cannot_make_an_attempt_compatible(self):
        self.fake_inference(lambda *_: completion())
        old = self.plan(MANUAL, timeout=30, manual=lambda *_: ("pass", "Audience headings present"))
        b.prepare(old).run(old.jobs[0])
        current = self.plan(MANUAL, timeout=900, run_dir=self.root / "current")
        results = Results(b.prepare(current), approved_archive=old.run_dir)
        self.assertEqual(results.run(results.jobs[0])["status"], "missing")
        path = old.run_dir / "environment.json"
        manifest = json.loads(path.read_text())
        path.write_text(json.dumps({**manifest, "timeout": 900}))
        self.assertEqual(results.run(results.jobs[0])["status"], "missing")

    def test_probe_fingerprints_ignore_fixture_python_modules(self):
        self.fixture.write_text(json.dumps({"files": {"hashlib.py": ""}}))
        env = b.Environment(probes=(("true",),))
        plan = self.plan(MANUAL, environments={"sample": env})
        benchmark = b.prepare(plan)
        runtime = benchmark.manifest["environments"]["sample"]
        self.assertIsNotNone(runtime["reuse_sha256"])
        self.assertTrue(runtime["probe_binaries"])

    def test_unreadable_retry_blocks_reuse_and_appears_in_both_reports(self):
        self.fake_inference(lambda *_: completion(usage={"output_tokens": 4}))
        verdicts = iter(("fail", "pass"))
        plan = self.plan(MANUAL, manual=lambda *_: (next(verdicts), "Audience headings checked"))
        fresh = Results(b.prepare(plan))
        damaged = self.recorded(fresh.run(plan.jobs[0]))
        fresh.run(plan.jobs[0])
        damaged.write_text("{")
        fresh.write_report()
        current = self.plan(MANUAL, run_dir=self.root / "current")
        reused = Results(b.prepare(current), approved_archive=plan.run_dir)
        self.assertEqual(reused.run(reused.jobs[0])["status"], "missing")
        reused.write_report()
        for root, origin in ((plan.run_dir, "current"), (current.run_dir, "archive")):
            with self.subTest(origin=origin):
                with (root / "results.csv").open(newline="") as output:
                    row, = [row for row in csv.DictReader(output) if row["attempt_id"] == damaged.stem]
                self.assertEqual(row["status"], "invalid")
                self.assertEqual(row["origin"], origin)
                self.assertEqual(row["output_tokens"], "")
                self.assertIn(damaged.name, (root / "report.md").read_text())

    def test_revision_comparison_uses_planned_variant_order(self):
        versions = {}
        for name in ("before", "after"):
            skill = self.root / name
            skill.mkdir()
            (skill / "SKILL.md").write_text(f"---\nname: {name}\ndescription: Draft notes.\n---\n")
            versions[name] = (skill,)
        responses = iter((
            completion("Ungrouped notes", usage={"output_tokens": 8}),
            completion("Grouped notes", usage={"output_tokens": 4}),
        ))
        self.fake_inference(lambda *_: next(responses))
        plan = self.plan(MANUAL, variants=versions,
                         validate=lambda _: {"skills": "pass", "resources": "pass"},
                         manual=lambda *args: ("pass" if args[-1] == "Grouped notes" else "fail", args[-1]))
        results = Results(b.prepare(plan))
        for job in results.jobs:
            results.run(job)
        results.write_report()
        self.assertIn("| current | before | after | 1 | 1 | 0 | 0 | unknown | unknown | -4 (1) |",
                      (plan.run_dir / "report.md").read_text())

    def test_invalidation_after_grading_clears_the_verdict_in_the_attempt(self):
        dependency = self.root / "guide.txt"
        dependency.write_text("Original guide")
        environment = b.Environment(mounts=((dependency, "/deps/guide.txt"),))

        def review(*_):
            dependency.write_text("Changed while grading")
            return "pass", "Audience headings present"

        self.fake_inference(lambda *_: completion())
        plan = self.plan(MANUAL, environments={"sample": environment}, manual=review)
        attempt = b.prepare(plan).run(plan.jobs[0])
        self.assertEqual(attempt["status"], "invalid")
        self.assertEqual(attempt["verdicts"], {"overall": "unverified"})
        self.assertEqual(attempt["components"]["overall"]["manual"]["verdict"], "pass")
        self.recorded(attempt)

    def test_inventory_detects_a_missing_retry_before_opening_archive(self):
        self.fake_inference(lambda *_: completion())
        verdicts = iter(("fail", "pass"))
        plan = self.plan(MANUAL, manual=lambda *_: (next(verdicts), "Audience headings checked"))
        benchmark = b.prepare(plan)
        path = self.recorded(benchmark.run(plan.jobs[0]))
        benchmark.run(plan.jobs[0])
        path.unlink()
        current = self.plan(MANUAL, run_dir=self.root / "current")
        results = Results(b.prepare(current), approved_archive=plan.run_dir)
        self.assertEqual(results.run(results.jobs[0])["status"], "missing")
        results.write_report()
        self.assertIn(path.name, (current.run_dir / "report.md").read_text())

    def test_reuse_rechecks_current_dependencies_and_installation(self):
        self.fake_inference(lambda *_: completion())
        dependency = self.root / "guide.txt"
        dependency.write_text("Original guide")
        environment = b.Environment(mounts=((dependency, "/deps/guide.txt"),))
        environments = {"sample": environment}
        old = self.plan(MANUAL, environments=environments, manual=lambda *_: ("pass", "Audience headings present"))
        b.prepare(old).run(old.jobs[0])
        current = self.plan(MANUAL, run_dir=self.root / "current", environments=environments)
        results = Results(b.prepare(current), approved_archive=old.run_dir)
        dependency.write_text("Changed guide")
        self.assertEqual(results.run(results.jobs[0])["status"], "missing")
        dependency.write_text("Original guide")
        self.assertEqual(results.run(results.jobs[0])["status"], "completed")
        (current.run_dir / "installations/0/config.toml").write_text("")
        results.write_report()
        with (current.run_dir / "results.csv").open(newline="") as output:
            row, = csv.DictReader(output)
        self.assertEqual(row["status"], "missing")
        self.assertIn("installation", row["note"])
        self.assertEqual(len(self.inference), 1)

    def test_report_preserves_fresh_attempts_alongside_reused_results(self):
        responses = iter((completion(usage={"output_tokens": 4}), completion(usage={"output_tokens": 7})))
        self.fake_inference(lambda *_: next(responses))
        old = self.plan(MANUAL, manual=lambda *_: ("pass", "Audience headings present"))
        b.prepare(old).run(old.jobs[0])
        current = self.plan(MANUAL, run_dir=self.root / "current",
                            manual=lambda *_: ("fail", "Audience headings absent"))
        benchmark = b.prepare(current)
        results = Results(benchmark, approved_archive=old.run_dir)
        self.assertEqual(results.run(results.jobs[0])["status"], "completed")
        benchmark.run(current.jobs[0])
        results.write_report()
        with (current.run_dir / "results.csv").open(newline="") as output:
            fresh, reused = csv.DictReader(output)
        self.assertEqual((fresh["origin"], fresh["output_tokens"]), ("current", "7"))
        self.assertEqual((reused["origin"], reused["output_tokens"]), ("reused", "4"))
        self.assertEqual(json.loads(fresh["verdicts"]), {"overall": "fail"})
        self.assertEqual(json.loads(reused["verdicts"]), {"overall": "pass"})

    def test_matched_comparison_pairs_reused_baseline_with_fresh_candidate(self):
        skill = self.root / "drafting"
        skill.mkdir()
        (skill / "SKILL.md").write_text("---\nname: drafting\ndescription: Draft notes.\n---\nGroup notes.\n")
        observed = iter((completion(usage={"output_tokens": 4}), completion(usage={"output_tokens": 7})))
        self.fake_inference(lambda *_: next(observed))
        old = self.plan(MANUAL, manual=lambda *_: ("fail", "Audience headings absent"))
        b.prepare(old).run(old.jobs[0])
        current = self.plan(MANUAL, run_dir=self.root / "current",
                            variants={"baseline": (), "drafting": (skill,)},
                            validate=lambda _: {"skills": "pass", "resources": "pass"},
                            manual=lambda *_: ("pass", "Audience headings present"))
        benchmark = b.prepare(current)
        results = Results(benchmark, approved_archive=old.run_dir)
        baseline, candidate = current.jobs
        self.assertEqual(results.run(baseline)["status"], "completed")
        self.assertEqual(results.run(candidate)["status"], "missing")
        benchmark.run(candidate)
        results.write_report()
        report = (current.run_dir / "report.md").read_text()
        self.assertIn("| reused to current | baseline | drafting | 1 | 1 | 0 | 0 | unknown | unknown | +3 (1) |",
                      report)
        self.assertIn("gap, resolved", report)
        self.assertIn("| mock | low | baseline | reused | 1 | unknown | unknown | 4 (1/1) |", report)
        self.assertIn("| mock | low | drafting | current | 1 | unknown | unknown | 7 (1/1) |", report)

    def test_fresh_report_rechecks_frozen_inputs_and_published_manifest(self):
        self.fake_inference(lambda *_: completion(usage={
            "input_tokens": 20, "cached_input_tokens": 4, "output_tokens": 7,
        }))
        plan = self.plan(MANUAL, manual=lambda *_: ("pass", "Audience headings present"))
        results = Results(b.prepare(plan))
        results.run(plan.jobs[0])
        fixture_path = plan.run_dir / "fixtures" / "sample.json"
        fixture = fixture_path.read_bytes()
        manifest_path = plan.run_dir / "environment.json"
        fixture_path.write_text("{}")
        results.write_report()
        with (plan.run_dir / "results.csv").open(newline="") as output:
            row, = csv.DictReader(output)
        self.assertEqual(row["status"], "invalid")
        self.assertIn("Frozen case inputs", row["note"])
        self.assertEqual([row[key] for key in ("cached_input_tokens", "uncached_input_tokens", "output_tokens")],
                         ["4", "16", "7"])
        fixture_path.write_bytes(fixture)
        manifest_path.unlink()
        results.write_report()
        with (plan.run_dir / "results.csv").open(newline="") as output:
            row, = csv.DictReader(output)
        self.assertEqual(json.loads(row["verdicts"]), {"overall": "unverified"})
        self.assertIn("configuration is missing", row["note"])
        self.assertNotIn("(environment.json)", (plan.run_dir / "report.md").read_text())

    def test_fresh_pass_does_not_hide_conflicting_historical_failure(self):
        self.fake_inference(lambda *_: completion())
        evidence = iter((("fail", "Audience headings absent"), ("pass", "Audience headings present")))
        old = self.plan(MANUAL, manual=lambda *_: next(evidence))
        archived = b.prepare(old)
        for _ in range(2):
            archived.run(old.jobs[0])
        skill = self.root / "drafting"
        skill.mkdir()
        (skill / "SKILL.md").write_text("---\nname: drafting\ndescription: Draft notes.\n---\nGroup notes.\n")
        current = self.plan(MANUAL, run_dir=self.root / "current",
                            variants={"baseline": (), "drafting": (skill,)},
                            validate=lambda _: {"skills": "pass", "resources": "pass"},
                            manual=lambda *_: ("pass", "Audience headings present"))
        benchmark = b.prepare(current)
        results = Results(benchmark, approved_archive=old.run_dir)
        self.assertEqual(results.run(results.jobs[0])["status"], "missing")
        for job in current.jobs:
            benchmark.run(job)
        results.write_report()
        with (current.run_dir / "results.csv").open(newline="") as output:
            rows = list(csv.DictReader(output))
        historical = [row for row in rows if row["origin"] == "archive"]
        self.assertEqual({json.loads(row["verdicts"])["overall"] for row in historical}, {"pass", "fail"})
        self.assertTrue(all((current.run_dir / row["evidence"]).is_file() for row in historical))
        self.assertNotIn("resolved", {row["status"] for row in rows})
        report = (current.run_dir / "report.md").read_text()
        self.assertIn("| current | baseline | drafting | 1 | 0 | 0 | 1 |", report)

    def test_repetition_coverage_combines_verified_outcomes_across_origins(self):
        self.fake_inference(lambda *_: completion())
        old = self.plan(MANUAL, manual=lambda *_: ("fail", "Audience headings absent"))
        b.prepare(old).run(old.jobs[0])
        current = self.plan(MANUAL, run_dir=self.root / "current", repetitions={"sample": 2},
                            manual=lambda *_: ("pass", "Audience headings present"))
        benchmark = b.prepare(current)
        results = Results(benchmark, approved_archive=old.run_dir)
        self.assertEqual(results.run(current.jobs[0])["status"], "completed")
        benchmark.run(current.jobs[1])
        results.write_report()
        report = (current.run_dir / "report.md").read_text()
        self.assertIn("Mixed verdicts for mock / low / baseline / sample / overall", report)
        self.assertNotIn("Fewer than two verified verdicts", report)

    def test_fill_gaps_reopens_saved_selections_and_matches_each_criterion(self):
        skill = self.root / "drafting"
        skill.mkdir()
        (skill / "SKILL.md").write_text("---\nname: drafting\ndescription: Draft notes.\n---\nGroup notes.\n")
        criteria = {"audience": "Group notes by audience", "issues": "Link each issue"}
        grading = {"kind": "hybrid", "components": dict.fromkeys(criteria, [MANUAL])}
        responses = iter(("archive baseline", "fresh baseline", "fresh candidate"))
        self.fake_inference(lambda *_: completion(next(responses), usage={"output_tokens": 4}))
        graded = []

        def review(key, _, work, response):
            graded.append((response, key))
            if response == "archive baseline":
                return ("fail", "Audience headings absent") if key == "audience" else ("unverified", "")
            return "pass", "Requirement met"

        old = self.plan(grading, criteria, manual=review)
        archived = b.prepare(old).run(old.jobs[0])
        current = self.plan(grading, criteria, run_dir=self.root / "current", manual=review,
                            variants={"baseline": (), "drafting": (skill,)},
                            validate=lambda _: {"skills": "pass", "resources": "pass"})
        benchmark = b.prepare(current)
        results = Results(benchmark, approved_archive=old.run_dir)
        baseline, candidate = current.jobs
        self.assertEqual(results.run(baseline)["verdicts"], {"audience": "fail", "issues": "unverified"})
        self.assertEqual(results.run(candidate)["status"], "missing")
        results.write_report()
        continuation = Results(benchmark, fill_gaps=True)
        self.assertEqual(continuation.run(baseline)["verdicts"], {"audience": "fail", "issues": "pass"})
        self.assertEqual(continuation.run(candidate)["verdicts"], {"audience": "pass", "issues": "pass"})
        self.assertEqual(Results(benchmark, fill_gaps=True).run(baseline)["verdicts"],
                         {"audience": "fail", "issues": "pass"})
        self.assertEqual(len(self.inference), 3)
        self.assertNotIn(("fresh baseline", "audience"), graded)
        Results(benchmark).write_report()
        report = (current.run_dir / "report.md").read_text()
        self.assertIn("| reused to current | baseline | drafting | 1 | 1 | 0 | 0 | unknown | unknown | unknown |", report)
        self.assertIn("| current | baseline | drafting | 1 | 0 | 0 | 1 | unknown | unknown | unknown |", report)
        self.assertIn(f"[{archived['attempt_id']}](../run/attempts/{archived['attempt_id']}.json)", report)
        self.assertIn(f"{archived['start']} to {archived['end']}", report)
        with (current.run_dir / "results.csv").open(newline="") as output:
            row, = [row for row in csv.DictReader(output) if row["origin"] == "reused"]
        self.assertEqual(json.loads(row["verdicts"]), {"audience": "fail", "issues": "unverified"})

    def test_pruning_fills_only_reviewed_gaps_and_keeps_archived_failure(self):
        criteria = {"audience": "Group notes by audience", "issues": "Link each issue"}
        grading = {"kind": "hybrid", "components": dict.fromkeys(criteria, [MANUAL])}
        observed = iter(("first archive", "second archive", "fresh gap"))
        self.fake_inference(lambda *_: completion(next(observed)))
        graded = []

        def review(key, _, work, response):
            graded.append((response, key))
            if response == "first archive":
                return ("fail", "Audience headings absent") if key == "audience" else ("unverified", "")
            return "pass", "Requirement met"

        pairs = (("mock", "low"), ("mock", "medium"))
        old = self.plan(grading, criteria, pairs=pairs, manual=review)
        archive = b.prepare(old)
        for job in archive.jobs:
            archive.run(job)
        current = self.plan(grading, criteria, run_dir=self.root / "current", pairs=pairs, manual=review)
        benchmark = b.prepare(current)
        scope = {"pruning_cases": ("sample",), "groups": [("routine", {"sample": ("audience", "draft")})]}
        results = Results(benchmark, approved_archive=old.run_dir)
        results.write_report(prune(current, results, **scope))
        continuation = Results(benchmark, fill_gaps=True)
        rows = dict(prune(current, continuation, **scope))
        first, second = current.jobs
        self.assertEqual(rows[first], {"audience": "fail", "issues": "pass"})
        self.assertEqual(rows[second], {"audience": "skipped", "issues": "pass"})
        self.assertEqual(len(self.inference), 3)
        self.assertNotIn(("fresh gap", "audience"), graded)
        Results(benchmark).write_report(rows.items())
        with (current.run_dir / "results.csv").open(newline="") as output:
            historical = {row["effort"]: json.loads(row["verdicts"]) for row in csv.DictReader(output)
                          if row["origin"] == "reused"}
        self.assertEqual(historical["low"]["audience"], "fail")
        self.assertEqual(historical["medium"]["audience"], "skipped")

    def test_gap_filling_requires_explicit_mode_and_an_intact_fresh_history(self):
        self.fake_inference(lambda *_: completion())
        old = self.plan(MANUAL, manual=lambda *_: ("unverified", "Missing evidence"))
        b.prepare(old).run(old.jobs[0])
        current = self.plan(MANUAL, run_dir=self.root / "current",
                            manual=lambda *_: ("fail", "Audience headings absent"))
        benchmark = b.prepare(current)
        reviewed = Results(benchmark, approved_archive=old.run_dir)
        self.assertEqual(reviewed.run(current.jobs[0])["status"], "missing")
        with self.assertRaisesRegex(ValueError, "explicit gap filling"):
            Results(benchmark).run(current.jobs[0])
        self.assertEqual(len(self.inference), 1)
        filled = Results(benchmark, fill_gaps=True)
        self.assertEqual(filled.run(current.jobs[0])["verdicts"], {"overall": "fail"})
        path, = (current.run_dir / "attempts").glob("*.json")
        path.unlink()
        blocked = Results(benchmark, fill_gaps=True).run(current.jobs[0])
        self.assertEqual(blocked["verdicts"], {"overall": "unverified"})
        self.assertIn("incomplete", blocked["gap"])
        self.assertEqual(len(self.inference), 2)

    def test_ambiguity_can_be_filled_without_selecting_an_archived_pass(self):
        self.fake_inference(lambda *_: completion())
        old = self.plan(MANUAL, manual=lambda *_: ("pass", "Audience headings present"))
        archive = b.prepare(old)
        for _ in range(2):
            archive.run(old.jobs[0])
        current = self.plan(MANUAL, run_dir=self.root / "current",
                            manual=lambda *_: ("pass", "Fresh audience headings present"))
        benchmark = b.prepare(current)
        reviewed = Results(benchmark, approved_archive=old.run_dir)
        self.assertEqual(reviewed.run(current.jobs[0])["status"], "missing")
        self.assertEqual(Results(benchmark, fill_gaps=True).run(current.jobs[0])["verdicts"], {"overall": "pass"})
        Results(benchmark).write_report()
        report = (current.run_dir / "report.md").read_text()
        self.assertIn("gap, resolved", report)
        self.assertIn("archive, completed — 2", report)
        self.assertEqual(len(self.inference), 3)

    def test_pruning_reports_a_new_skip_after_filling_a_gap_with_a_failure(self):
        self.fake_inference(lambda *_: completion())
        pairs = (("mock", "low"), ("mock", "medium"))
        old = self.plan(MANUAL, pairs=pairs, manual=lambda *_: ("unverified", "Missing evidence"))
        archive = b.prepare(old)
        for job in archive.jobs:
            archive.run(job)
        current = self.plan(MANUAL, pairs=pairs, run_dir=self.root / "current",
                            manual=lambda *_: ("fail", "Audience headings absent"))
        benchmark = b.prepare(current)
        scope = {"pruning_cases": ("sample",), "groups": [("routine", {"sample": ("overall", "draft")})]}
        reviewed = Results(benchmark, approved_archive=old.run_dir)
        reviewed.write_report(prune(current, reviewed, **scope))
        continuation = Results(benchmark, fill_gaps=True)
        continuation.write_report(prune(current, continuation, **scope))
        with (current.run_dir / "results.csv").open(newline="") as output:
            second, = [row for row in csv.DictReader(output) if row["effort"] == "medium"]
        self.assertEqual(second["status"], "skipped")
        self.assertEqual(json.loads(second["verdicts"]), {"overall": "skipped"})
        Results(benchmark).write_report()
        with (current.run_dir / "results.csv").open(newline="") as output:
            regenerated, = [row for row in csv.DictReader(output) if row["effort"] == "medium"]
        self.assertEqual(regenerated, second)
        self.assertEqual(len(self.inference), 3)

    def test_gap_filling_holds_when_conflicting_archive_inputs_disappear(self):
        self.fake_inference(lambda *_: completion())
        verdicts = iter(("pass", "fail"))
        old = self.plan(MANUAL, manual=lambda *_: (next(verdicts), "Audience headings checked"))
        archive = b.prepare(old)
        original = [archive.run(old.jobs[0]) for _ in range(2)]
        current = self.plan(MANUAL, run_dir=self.root / "current",
                            manual=lambda *_: ("pass", "Fresh audience headings present"))
        benchmark = b.prepare(current)
        review = Results(benchmark, approved_archive=old.run_dir)
        self.assertEqual(review.run(current.jobs[0])["status"], "missing")
        state = json.loads((current.run_dir / "reuse.json").read_text())
        self.assertEqual(state["selections"][0]["observed"],
                         {record["attempt_id"]: {"checksum": record["attempt_sha256"], "criteria": ["overall"],
                                                "failures": ["overall"] if record["verdicts"]["overall"] == "fail" else []}
                          for record in original})
        (old.run_dir / "fixtures" / "sample.json").unlink()
        resumed = Results(benchmark, fill_gaps=True)
        held = resumed.run(current.jobs[0])
        self.assertEqual(held["verdicts"], {"overall": "unverified"})
        self.assertIn("missing or changed", held["gap"])
        resumed.write_report()
        self.assertNotIn("gap, resolved", (current.run_dir / "report.md").read_text())
        self.assertEqual(len(self.inference), 2)

    def test_narrowed_archive_review_keeps_evidence_for_later_overlapping_criteria(self):
        self.fake_inference(lambda *_: completion())
        criteria = {"audience": "Group notes by audience", "issues": "Link each issue"}
        grading = {"kind": "hybrid", "components": dict.fromkeys(criteria, [MANUAL])}

        def review(key, *_):
            return ("fail", "Audience headings absent") if key == "audience" else ("unverified", "")

        old = self.plan(grading, criteria, manual=review)
        archived = b.prepare(old).run(old.jobs[0])
        current = self.plan(grading, criteria, run_dir=self.root / "current",
                            manual=lambda *_: ("pass", "Fresh result meets the criterion"))
        benchmark = b.prepare(current)
        preview = Results(benchmark, approved_archive=old.run_dir)
        job = current.jobs[0]
        self.assertEqual(preview.run(job)["verdicts"], {"audience": "fail", "issues": "unverified"})
        fixture_path = old.run_dir / "fixtures" / "sample.json"
        fixture = fixture_path.read_bytes()
        fixture_path.unlink()
        narrower = Results(benchmark, approved_archive=old.run_dir)
        issues_only = replace(job, active=("issues",))
        self.assertEqual(narrower.run(issues_only)["status"], "missing")
        observed = json.loads((current.run_dir / "reuse.json").read_text())["selections"][0]["observed"]
        self.assertEqual(observed[archived["attempt_id"]]["criteria"], ["audience"])
        held = Results(benchmark, fill_gaps=True).run(job)
        self.assertEqual(held["verdicts"], dict.fromkeys(criteria, "unverified"))
        self.assertIn("missing or changed", held["gap"])
        fixture_path.write_bytes(fixture)
        Results(benchmark).write_report()
        with (current.run_dir / "results.csv").open(newline="") as output:
            row, = [row for row in csv.DictReader(output) if row["origin"] == "archive"]
        self.assertEqual(json.loads(row["verdicts"])["audience"], "fail")
        self.assertEqual(len(self.inference), 1)

    def test_report_lists_a_single_historical_failure_discovered_during_gap_filling(self):
        self.fake_inference(lambda *_: completion())
        old = self.plan(MANUAL, manual=lambda *_: ("fail", "Audience headings absent"))
        archive = b.prepare(old)
        current = self.plan(MANUAL, run_dir=self.root / "current",
                            manual=lambda *_: ("pass", "Fresh audience headings present"))
        benchmark = b.prepare(current)
        reviewed = Results(benchmark, approved_archive=old.run_dir)
        self.assertEqual(reviewed.run(current.jobs[0])["status"], "missing")
        historical = archive.run(old.jobs[0])
        continuation = Results(benchmark, fill_gaps=True)
        self.assertEqual(continuation.run(current.jobs[0])["verdicts"], {"overall": "fail"})
        Results(benchmark).write_report()
        with (current.run_dir / "results.csv").open(newline="") as output:
            row, = [row for row in csv.DictReader(output) if row["origin"] == "archive"]
        self.assertEqual(row["attempt_id"], historical["attempt_id"])
        self.assertEqual(json.loads(row["verdicts"]), {"overall": "fail"})
        report = (current.run_dir / "report.md").read_text()
        self.assertIn(row["evidence"], report)
        self.assertIn(historical["start"], report)
        self.assertEqual(len(self.inference), 2)

    def test_complementary_fresh_attempts_resolve_the_same_archive_gap(self):
        self.fake_inference(lambda *_: completion())
        criteria = {"audience": "Group notes by audience", "issues": "Link each issue"}
        grading = {"kind": "hybrid", "components": dict.fromkeys(criteria, [MANUAL])}
        old = self.plan(grading, criteria, manual=lambda *_: ("unverified", "Missing evidence"))
        b.prepare(old).run(old.jobs[0])
        current = self.plan(grading, criteria, run_dir=self.root / "current", manual=lambda *_: ("pass", "Present"))
        benchmark = b.prepare(current)
        reviewed = Results(benchmark, approved_archive=old.run_dir)
        self.assertEqual(reviewed.run(current.jobs[0])["status"], "missing")
        continuation = Results(benchmark, fill_gaps=True)
        for key in criteria:
            continuation.run(replace(current.jobs[0], active=(key,)))
        continuation.write_report()
        self.assertIn("gap, resolved", (current.run_dir / "report.md").read_text())
        self.assertEqual(len(self.inference), 3)

    def test_new_pruning_skip_excludes_previously_reused_verdict_and_usage(self):
        skill = self.root / "drafting"
        skill.mkdir()
        (skill / "SKILL.md").write_text("---\nname: drafting\ndescription: Draft notes.\n---\nGroup notes.\n")
        observed = iter(("archive low baseline", "archive low candidate", "archive medium baseline",
                         "archive medium candidate", "fresh low baseline"))
        self.fake_inference(lambda *_: completion(next(observed), usage={"output_tokens": 4}))

        def review(*args):
            response = args[-1]
            if response == "archive low baseline":
                return "unverified", ""
            return ("fail" if response == "fresh low baseline" else "pass", response)

        pairs = (("mock", "low"), ("mock", "medium"))
        variants = {"baseline": (), "drafting": (skill,)}
        validate = lambda _: {"skills": "pass", "resources": "pass"}
        old = self.plan(MANUAL, pairs=pairs, variants=variants, validate=validate, manual=review)
        archive = b.prepare(old)
        original = [archive.run(job) for job in archive.jobs]
        current = self.plan(MANUAL, run_dir=self.root / "current", pairs=pairs,
                            variants=variants, validate=validate, manual=review)
        benchmark = b.prepare(current)
        scope = {"pruning_cases": ("sample",), "groups": [("routine", {"sample": ("overall", "draft")})]}
        selected = Results(benchmark, approved_archive=old.run_dir)
        selected.write_report(prune(current, selected, **scope))
        continuation = Results(benchmark, fill_gaps=True)
        continuation.write_report(prune(current, continuation, **scope))
        Results(benchmark).write_report()
        with (current.run_dir / "results.csv").open(newline="") as output:
            historical, skipped = [row for row in csv.DictReader(output)
                                   if row["effort"] == "medium" and row["variant"] == "baseline"]
        self.assertEqual(historical["origin"], "archive")
        self.assertEqual(json.loads(historical["verdicts"]), {"overall": "pass"})
        self.assertEqual(historical["attempt_id"], original[2]["attempt_id"])
        self.assertEqual(skipped["status"], "skipped")
        self.assertEqual(json.loads(skipped["verdicts"]), {"overall": "skipped"})
        self.assertEqual(skipped["output_tokens"], "")
        report = (current.run_dir / "report.md").read_text()
        self.assertIn(historical["evidence"], report)
        self.assertNotIn("| mock | medium | baseline | reused |", report)
        self.assertNotIn("| mock | medium | reused | baseline | drafting |", report)
        self.assertEqual(len(self.inference), 5)

    def test_fresh_pruning_retry_retains_group_and_unique_comparisons(self):
        skill = self.root / "drafting"
        skill.mkdir()
        (skill / "SKILL.md").write_text("---\nname: drafting\ndescription: Draft notes.\n---\nGroup notes.\n")
        self.fake_inference(lambda *_: completion(usage={"output_tokens": 4}))
        grades = iter(("fail", "pass", "unverified", "pass", "pass", "pass",
                       "pass", "pass", "pass", "pass", "pass", "unverified"))
        plan = self.plan(MANUAL, variants={"baseline": (), "drafting": (skill,)},
                         validate=lambda _: {"skills": "pass", "resources": "pass"},
                         manual=lambda *_: (next(grades), "Audience headings checked"))
        for case in ("release", "hotfix"):
            plan.cases[case] = b.freeze(plan.run_dir, case, f"Draft {case} notes.", "Group notes.",
                                        self.fixture, MANUAL)
        members = {case: ("overall", case) for case in plan.cases}
        benchmark = b.prepare(plan)
        for _ in range(2):
            results = Results(benchmark)
            rows = prune(plan, results, pruning_cases=members, groups=[("routine", members)])
            results.write_report(rows)
            self.assertEqual(dict(rows)[plan.jobs[0]], {"overall": "fail"})
        Results(benchmark).write_report()
        with (plan.run_dir / "results.csv").open(newline="") as output:
            candidates = [json.loads(row["verdicts"])["overall"] for row in csv.DictReader(output)
                          if row["variant"] == "drafting"]
        self.assertCountEqual(candidates, ["pass"] * 5 + ["unverified"])
        report = (plan.run_dir / "report.md").read_text()
        self.assertIn("Mixed verdicts for mock / low / baseline / sample / overall", report)
        self.assertIn("| mock | low | current | baseline | drafting | 1 | 0 | 0 | 1 | unknown | unknown | unknown |", report)
        self.assertEqual(len(self.inference), 12)

    def test_fresh_pruning_retry_uses_verified_failures_before_any_report(self):
        self.fake_inference(lambda *_: completion())
        grades = iter(("fail", "pass", "pass"))
        plan = self.plan(MANUAL, pairs=(("mock", "low"), ("mock", "medium")),
                         manual=lambda *_: (next(grades), "Audience headings checked"))
        benchmark = b.prepare(plan)
        low, medium = benchmark.jobs
        benchmark.run(low)
        rows = dict(prune(plan, benchmark, pruning_cases=("sample",)))
        self.assertEqual(rows[low], {"overall": "fail"})
        self.assertEqual(rows[medium], {"overall": "skipped"})
        self.assertEqual(len(self.inference), 2)

    def test_fresh_pruning_retry_stops_if_an_attempt_is_damaged_or_missing(self):
        self.fake_inference(lambda *_: completion())
        plan = self.plan(MANUAL, manual=lambda *_: ("fail", "Audience headings absent"))
        benchmark = b.prepare(plan)
        path = self.recorded(benchmark.run(benchmark.jobs[0]))
        attempt = json.loads(path.read_text())
        attempt["verdicts"]["overall"] = "pass"
        path.write_text(json.dumps(attempt))
        with self.assertRaisesRegex(ValueError, "checksum"):
            prune(plan, Results(benchmark), pruning_cases=("sample",))
        path.unlink()
        with self.assertRaisesRegex(ValueError, "history is incomplete"):
            prune(plan, Results(benchmark), pruning_cases=("sample",))
        self.assertEqual(len(self.inference), 1)

    def test_retry_prunes_fresh_medium_outcome_but_keeps_spend(self):
        skill = self.root / "drafting"
        skill.mkdir()
        (skill / "SKILL.md").write_text("---\nname: drafting\ndescription: Draft notes.\n---\nGroup notes.\n")
        options = dict(pairs=(("mock", "low"), ("mock", "medium")),
                       variants={"baseline": (), "drafting": (skill,)},
                       validate=lambda _: {"skills": "pass", "resources": "pass"})
        self.fake_inference(lambda *_: completion(usage={"output_tokens": 4}))
        old = self.plan(MANUAL, **options)
        b.prepare(old)
        grades = iter(("unverified", "pass", "pass", "pass", "fail"))
        current = self.plan(MANUAL, run_dir=self.root / "current", **options,
                            manual=lambda *_: (next(grades), "Audience headings checked"))
        benchmark = b.prepare(current)
        scope = {"pruning_cases": ("sample",), "groups": [("routine", {"sample": ("overall", "draft")})]}
        selected = Results(benchmark, approved_archive=old.run_dir)
        selected.write_report(prune(current, selected, **scope))
        for _ in range(2):
            continuation = Results(benchmark, fill_gaps=True)
            continuation.write_report(prune(current, continuation, **scope))
        Results(benchmark).write_report()
        report = (current.run_dir / "report.md").read_text()
        self.assertIn("| mock | medium | baseline | current | 1 | unknown | unknown | 4 (1/1) |", report)
        self.assertNotIn("| mock | medium | current | baseline | drafting |", report)
        with (current.run_dir / "results.csv").open(newline="") as output:
            row, = [row for row in csv.DictReader(output) if row["origin"] == "current"
                    and row["effort"] == "medium" and row["variant"] == "baseline"]
        self.assertEqual(json.loads(row["verdicts"]), {"overall": "skipped"})
        self.assertEqual(len(self.inference), 5)

    def test_late_inherited_failure_preserves_other_selected_criteria(self):
        self.fake_inference(lambda *_: completion())
        criteria = {"audience": "Group notes by audience", "issues": "Link issues"}
        grading = {"kind": "hybrid", "components": dict.fromkeys(criteria, [MANUAL])}
        ancestor = self.plan(grading, criteria, manual=lambda *_: ("fail", "Audience headings absent"))
        b.prepare(ancestor).run(replace(ancestor.jobs[0], active=("audience",)))
        old = self.plan(grading, criteria, run_dir=self.root / "old",
                        manual=lambda *_: ("pass", "Audience headings and issue links present"))
        archive = b.prepare(old)
        original = archive.run(old.jobs[0])
        current = self.plan(grading, criteria, run_dir=self.root / "current")
        benchmark = b.prepare(current)
        job = current.jobs[0]
        selected = Results(benchmark, approved_archive=old.run_dir)
        self.assertEqual(selected.run(job)["verdicts"], {"audience": "pass", "issues": "pass"})
        Results(archive, approved_archive=ancestor.run_dir).run(old.jobs[0])
        shutil.rmtree(ancestor.run_dir)
        expected = {"audience": "unverified", "issues": "pass"}
        selected.write_report()
        with (current.run_dir / "results.csv").open(newline="") as output:
            row, = csv.DictReader(output)
        self.assertEqual(row["attempt_id"], original["attempt_id"])
        self.assertEqual(json.loads(row["verdicts"]), expected)
        self.assertEqual(Results(benchmark, fill_gaps=True).run(job)["verdicts"], expected)
        self.assertEqual(selected.run(job)["verdicts"], expected)
        self.assertEqual(len(self.inference), 2)

    def test_reuse_fails_closed_on_inherited_conflict_without_opening_ancestor(self):
        self.fake_inference(lambda *_: completion())
        verdicts = iter(("pass", "fail"))
        ancestor = self.plan(MANUAL, manual=lambda *_: (next(verdicts), "Audience headings checked"))
        a = b.prepare(ancestor)
        for job in (a.jobs[0], a.jobs[0]):
            a.run(job)
        derived = self.plan(MANUAL, run_dir=self.root / "derived",
                            manual=lambda *_: ("pass", "Fresh audience headings present"))
        b_run = b.prepare(derived)
        selected = Results(b_run, approved_archive=ancestor.run_dir)
        self.assertEqual(selected.run(b_run.jobs[0])["status"], "missing")
        continuation = Results(b_run, fill_gaps=True)
        self.assertEqual(continuation.run(b_run.jobs[0])["verdicts"], {"overall": "fail"})
        continuation.write_report()
        attempt_path, = (derived.run_dir / "attempts").glob("*.json")
        attempt = json.loads(attempt_path.read_text())
        self.assertEqual(attempt["verdicts"], {"overall": "pass"})
        self.assertEqual(attempt["inherited_failures"], ["overall"])
        shutil.rmtree(ancestor.run_dir)
        for mode in ("local review", "attempt marker"):
            with self.subTest(mode=mode):
                if mode == "local review":
                    edited = {**attempt, "inherited_failures": []}
                    edited["attempt_sha256"] = b.attempt_digest(edited)
                    attempt_path.write_text(json.dumps(edited))
                else:
                    attempt_path.write_text(json.dumps(attempt))
                    (derived.run_dir / "reuse.json").unlink()
                current = self.plan(MANUAL, run_dir=self.root / mode)
                prepared = b.prepare(current)
                reused = Results(prepared, approved_archive=derived.run_dir)
                outcome = reused.run(prepared.jobs[0])
                self.assertEqual(outcome["status"], "missing")
                self.assertEqual(outcome["verdicts"], {"overall": "unverified"})
                self.assertIn("inherited failures", outcome["gap"])
                self.assertEqual(Results(prepared, fill_gaps=True).run(prepared.jobs[0])["status"], "missing")
                reused.write_report()
                report = (current.run_dir / "report.md").read_text()
                self.assertIn("inherited failures", report)
                self.assertNotIn(attempt["attempt_id"], report)
        self.assertEqual(len(self.inference), 3)

    def test_skipped_archived_failure_does_not_block_coverage_for_other_criteria(self):
        self.fake_inference(lambda *_: completion())
        criteria = {"audience": "Group notes by audience", "issues": "Link issues"}
        grading = {"kind": "hybrid", "components": dict.fromkeys(criteria, [MANUAL])}
        old = self.plan(grading, criteria, manual=lambda key, *_: (
            ("fail", "Audience headings absent") if key == "audience" else ("unverified", "")
        ))
        b.prepare(old).run(old.jobs[0])
        current = self.plan(grading, criteria, run_dir=self.root / "current",
                            manual=lambda *_: ("pass", "Issues linked"))
        benchmark = b.prepare(current)
        job = current.jobs[0]
        reviewed = Results(benchmark, approved_archive=old.run_dir)
        self.assertEqual(reviewed.run(job)["verdicts"], {"audience": "fail", "issues": "unverified"})
        continuation = Results(benchmark, fill_gaps=True)
        continuation.run(replace(job, active=("issues",)))
        continuation.write_report([(job, {"audience": "skipped", "issues": "pass"})])
        with (current.run_dir / "results.csv").open(newline="") as output:
            fresh, historical, gap = csv.DictReader(output)
        self.assertEqual(json.loads(fresh["verdicts"]), {"audience": "skipped", "issues": "pass"})
        self.assertEqual(json.loads(historical["verdicts"]), {"audience": "fail"})
        self.assertEqual(gap["status"], "resolved")

    def test_invalid_inherited_criterion_leaves_a_reportable_gap(self):
        self.fake_inference(lambda *_: completion())
        old = self.plan(MANUAL, manual=lambda *_: ("pass", "Audience headings present"))
        record = b.prepare(old).run(old.jobs[0])
        path = self.recorded(record)
        changed = {**record, "inherited_failures": ["bogus"]}
        changed["attempt_sha256"] = b.attempt_digest(changed)
        path.write_text(json.dumps(changed))
        current = self.plan(MANUAL, run_dir=self.root / "current")
        benchmark = b.prepare(current)
        reviewed = Results(benchmark, approved_archive=old.run_dir)
        self.assertEqual(reviewed.run(current.jobs[0])["status"], "missing")
        Results(benchmark).write_report()
        report = (current.run_dir / "report.md").read_text()
        self.assertIn("damaged attempt record", report)
        self.assertIn(path.name, report)
        self.assertEqual(len(self.inference), 1)

    def test_token_usage_distinguishes_zero_unknown_and_inconsistent_counts(self):
        self.assertEqual(token_usage({"input_tokens": 19, "cached_input_tokens": 0,
                                      "output_tokens": False}), {
            "cached_input_tokens": 0, "uncached_input_tokens": 19, "output_tokens": None,
        })
        self.assertEqual(token_usage({"input_tokens": 2, "cached_input_tokens": 3,
                                      "output_tokens": 0}), {
            "cached_input_tokens": None, "uncached_input_tokens": None, "output_tokens": 0,
        })
        self.assertIsNone(token_usage({"input_tokens": 19})["uncached_input_tokens"])


if __name__ == "__main__":
    unittest.main()
