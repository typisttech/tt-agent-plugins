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
import benchmark_archive as archive
import benchmark_install as installer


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
    *"features list") exit 0 ;;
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

    def archive_plan(self, name, verdict="pass", **options):
        options.setdefault("manual", lambda *_: (verdict, "Checked the draft."))
        plan = self.plan(options.pop("grading", MANUAL), run_dir=self.root / name, **options)
        return plan, b.prepare(plan)

    def test_original_is_read_only_and_requires_exact_authorization(self):
        self.fake_inference(lambda *_: completion())
        plan, original = self.archive_plan("original")
        records = archive.fresh(plan, original)
        root = plan.run_dir
        before = b.tree(root)
        with self.assertRaises(ValueError):
            original.run(plan.jobs[0])
        with self.assertRaises(ValueError):
            archive.fresh(plan, original)
        _, current = self.archive_plan("current", manual=lambda *_: self.fail("regraded"))
        offers = archive.history(current)
        self.assertEqual(list(offers), ["original"])
        with self.assertRaises(ValueError):
            archive.history(current, approved=("original", "wrong"))
        approval = next(iter(offers.items()))
        self.assertEqual(archive.history(current, approved=approval), records)
        self.assertEqual(b.tree(root), before)
        self.assertFalse((self.root / "current/report.md").exists())
        self.assertEqual(len(self.inference), 1)
        for path in ("report.md", "results.csv", "environment.json", "fixtures/sample.json",
                     "checks/sample/grading.json", "installations/0/config.toml", "complete.json"):
            with self.subTest(path=path):
                data = (root / path).read_bytes()
                (root / path).write_bytes(data + b"x")
                self.assertEqual(archive.history(current), {})
                (root / path).write_bytes(data)
        next((root / "attempts").iterdir()).unlink()
        with self.assertRaises(ValueError):
            archive.history(current, approved=approval)

    def test_conflicts_block_even_an_approved_original(self):
        self.fake_inference(lambda *_: completion())
        archive.fresh(*self.archive_plan("a"))
        _, current = self.archive_plan("current")
        approval = next(iter(archive.history(current).items()))
        archive.fresh(*self.archive_plan("b", "fail"))
        with self.assertRaisesRegex(ValueError, "conflicting"):
            archive.history(current, approved=approval)

    def test_cross_worktree_failure_vetoes_matching_installation(self):
        self.fake_inference(lambda *_: completion())
        source = self.root / "first/example"
        source.mkdir(parents=True)
        (source / "SKILL.md").write_text("Example")
        other = shutil.copytree(source, self.root / "second/example")

        def prepare(name, path, verdict="pass"):
            return self.archive_plan(name, verdict, variants={"baseline": (), "example": (path,)},
                                     validate=lambda _: {"skills": "pass", "resources": "pass"})

        archive.fresh(*prepare("passes", source))
        _, current = prepare("current", source)
        approval = next(iter(archive.history(current).items()))
        plan, original = prepare("fails", other, "fail")
        archive.fresh(plan, original)
        with self.assertRaisesRegex(ValueError, "conflicting"):
            archive.history(current, approved=approval)
        env = json.loads((plan.run_dir / "environment.json").read_bytes())
        entry, = env["variants"]["example"]["sources"]
        self.assertEqual(entry["source"], str(other.resolve()))
        self.assertEqual(entry["installed"], "/home/.codex/skills/example")

    def test_default_repetition_matches_explicit_one_for_conflicts(self):
        self.fake_inference(lambda *_: completion())
        archive.fresh(*self.archive_plan("passes"))
        path = self.root / "passes/environment.json"
        env = json.loads(path.read_bytes())
        self.assertEqual(env["repetitions"], {"sample": 1})
        # Earlier archives omitted default counts.
        path.write_text(json.dumps(dict(env, repetitions={})))
        self.reseal(path.parent)
        _, current = self.archive_plan("current", repetitions={"sample": 1})
        self.assertEqual(list(archive.history(current)), ["passes"])
        archive.fresh(*self.archive_plan("fails", "fail", repetitions={"sample": 1}))
        with self.assertRaisesRegex(ValueError, "conflicting"):
            archive.history(current)

    def test_combined_pruning_compares_retained_revision_outcomes_and_usage(self):
        members = {case: ("eligible", case) for case in ("a", "b", "c")}
        variants = {"baseline": ()}
        for name in ("old", "new"):
            source = self.root / name
            source.mkdir()
            (source / "SKILL.md").write_text(name)
            variants[name] = (source,)

        def prepare(name):
            root = self.root / name
            criteria = {"eligible": "Group notes", "retained": "Mention changes"}
            grading = {"kind": "hybrid", "components": {key: [MANUAL] for key in criteria}}
            cases = {case: b.freeze(root, case, f"Draft {case}", criteria, self.fixture, grading)
                     for case in members}
            plan = b.Plan(root, cases, variants, (("mock", "low"),),
                          validate=lambda _: {"skills": "pass", "resources": "pass"},
                          manual=lambda key, part, work, answer: (answer, "Reviewed the draft."))
            return plan, b.prepare(plan)

        def respond(prefix, *_):
            changed = "/home/.codex/skills/new" in prefix
            usage = {"input_tokens": 15, "cached_input_tokens": 5, "output_tokens": 4 if changed else 2}
            return completion("fail" if changed else "pass", usage=usage)

        self.fake_inference(respond)
        plan, original = prepare("combined")
        archive.fresh(plan, original, pruning_cases=members, groups=[("routine", members)])
        report = (plan.run_dir / "report.md").read_text()
        self.assertEqual(report.count('"eligible": "skipped"'), 6)
        self.assertEqual(report.count("retained pass to fail. Token change 0 / 0 / 2"), 3)
        self.assertEqual(report.count(". Token change "), 3)
        self.assertEqual(report.count("Different evaluation scopes"), 6)
        _, current = prepare("current")
        self.assertEqual(archive.history(current), {})

    def test_unverified_criterion_does_not_hide_matched_outcomes(self):
        rows = [
            (b.Job("a", "m", "low", "old"), {"x": "pass", "y": "unverified"}),
            (b.Job("a", "m", "low", "new"), {"x": "fail", "y": "pass"}),
        ]
        attempts = {job: {"status": "completed", "attempt_id": job.variant} for job, _ in rows}
        archive._reports(self.root, "start", "end", rows, attempts)
        report = (self.root / "report.md").read_text()
        self.assertIn("x pass to fail", report)
        self.assertIn('"y": "unverified"', report)
        self.assertNotIn("y unverified to pass", report)
        self.assertIn("Token change unknown / unknown / unknown", report)

    def test_partial_failure_vetoes_complete_passes(self):
        self.fake_inference(lambda *_: completion())
        members = {case: ("overall", case) for case in ("a", "b", "c")}

        def prepare(name, verdict="pass"):
            root = self.root / name
            cases = {case: b.freeze(root, case, f"Draft {case}", "Write", self.fixture, MANUAL)
                     for case in members}
            plan = b.Plan(root, cases, {"baseline": ()}, (("mock", "low"), ("mock", "high")),
                          manual=lambda *_: (verdict, "Checked the draft."))
            return plan, b.prepare(plan)

        archive.fresh(*prepare("passes"))
        _, current = prepare("current")
        approval = next(iter(archive.history(current).items()))
        partial = archive.fresh(*prepare("partial", "fail"), pruning_cases=members,
                                groups=[("routine", members)])
        self.assertEqual(len(partial), 3)
        with self.assertRaisesRegex(ValueError, "conflicting"):
            archive.history(current, approved=approval)
        with self.assertRaisesRegex(ValueError, "conflicting"):
            archive.history(current)
        (self.root / "passes/complete.json").unlink()
        self.assertEqual(archive.history(current), {})

    def test_verified_conflict_with_unverified_peer(self):
        self.fake_inference(lambda *_: completion())

        def prepare(name, manual):
            grading = {"kind": "hybrid", "components": {"a": [MANUAL], "b": [MANUAL]}}
            plan = self.plan(grading, {"a": "Draft", "b": "Describe"},
                             run_dir=self.root / name, manual=manual)
            return plan, b.prepare(plan)

        archive.fresh(*prepare("passes", lambda *_: ("pass", "Checked.")))
        archive.fresh(*prepare("partial", lambda key, *_: ("fail" if key == "a" else "unverified",
                                                            "Checked.")))
        _, current = prepare("current", None)
        with self.assertRaisesRegex(ValueError, "conflicting"):
            archive.history(current)

    def test_permission_changes_invalidate_original(self):
        self.fake_inference(lambda *_: completion())
        source = self.root / "example"
        source.mkdir()
        source.chmod(0o755)
        skill = source / "SKILL.md"
        skill.write_text("Example")
        skill.chmod(0o755)
        options = dict(grading=None, variants={"baseline": (), "example": (source,)},
                       validate=lambda _: {"skills": "pass", "resources": "pass"})
        plan, original = self.archive_plan("original", **options)
        archive.fresh(plan, original)
        _, current = self.archive_plan("current", **options)
        self.assertEqual(list(archive.history(current)), ["original"])
        for path in (self.grader, skill, source):
            with self.subTest(path=path):
                path.chmod(0o555)
                _, changed = self.archive_plan("changed-" + path.name, **options)
                self.assertEqual(archive.history(changed), {})
                path.chmod(0o755)
        for path in ("checks/sample/verify", "installations/1/skills/example/SKILL.md"):
            with self.subTest(path=path):
                (plan.run_dir / path).chmod(0o555)
                self.assertEqual(archive.history(current), {})
                (plan.run_dir / path).chmod(0o755)

    def test_reuse_requires_full_exact_plan(self):
        self.fake_inference(lambda *_: completion())
        archive.fresh(*self.archive_plan("a"))
        for index, change in enumerate((
            {"prompt": "Different"}, {"pairs": (("mock", "high"),)},
            {"pairs": (("other", "low"),)}, {"repetitions": {"sample": 2}},
            {"grading": dict(MANUAL, rubric="Different")}, {"timeout": 1},
            {"environments": {"sample": b.Environment(variables={"A": "one"})}},
        )):
            with self.subTest(change=change):
                _, current = self.archive_plan(f"current-{index}", **change)
                self.assertEqual(archive.history(current), {})
        self.assertEqual(len(self.inference), 1)

    def test_hybrid_original_keeps_verified_failures_without_regrading(self):
        self.fake_inference(lambda *_: completion())
        def prepare(name):
            grading = {"kind": "hybrid", "components": {"draft": [MANUAL, {"kind": "executable"}]}}
            plan = self.plan(
                grading, {"draft": "Update and describe the draft."}, run_dir=self.root / name,
                manual=lambda *_: ("pass", "Described the result."),
                controls={"sample": {"draft": {"pass": self.passing}}},
            )
            return plan, b.prepare(plan)

        plan, original = prepare("a")
        results = archive.fresh(plan, original)
        self.assertEqual(results[plan.jobs[0]]["verdicts"], {"draft": "fail"})
        _, current = prepare("current")
        self.assertEqual(list(archive.history(current)), ["a"])
        path = next((plan.run_dir / "attempts").iterdir())
        record = json.loads(path.read_bytes())
        record["components"]["draft"]["manual"]["evidence"] = ""
        path.write_text(json.dumps(record))
        self.reseal(plan.run_dir)
        self.assertEqual(archive.history(current), {})

    def reseal(self, root):
        marker = root / "complete.json"
        info = json.loads(marker.read_bytes())
        info["files"] = archive._files(root)
        marker.write_text(json.dumps(info))

    def test_duplicate_jobs_rejected_even_with_matching_hashes(self):
        self.fake_inference(lambda *_: completion())
        plan, original = self.archive_plan("a")
        archive.fresh(plan, original)
        folder = plan.run_dir / "attempts"
        record = json.loads(next(folder.iterdir()).read_bytes())
        record["attempt_id"] = "duplicate"
        (folder / "duplicate.json").write_text(json.dumps(record))
        self.reseal(plan.run_dir)
        _, current = self.archive_plan("current")
        self.assertEqual(archive.history(current), {})

    def test_skipped_and_unverified_results_reported_but_never_offered(self):
        self.fake_inference(lambda *_: completion())
        pairs = (("mock", "low"), ("mock", "high"))
        plan, original = self.archive_plan("a", "fail", pairs=pairs)
        archive.fresh(plan, original, pruning_cases=["sample"])
        self.assertIn("skipped", (plan.run_dir / "report.md").read_text())
        archive.fresh(*self.archive_plan("b", pairs=pairs, manual=None))
        _, current = self.archive_plan("current", pairs=pairs)
        self.assertEqual(archive.history(current), {})
        self.assertEqual(len(self.inference), 3)

    def test_impact_tokens_and_provenance(self):
        source = self.root / "example"
        source.mkdir()
        (source / "SKILL.md").write_text("Example")
        usage = iter([
            {"input_tokens": 15, "cached_input_tokens": 5, "output_tokens": 3},
            {"input_tokens": 14, "cached_input_tokens": 6, "output_tokens": 2},
        ])
        self.fake_inference(lambda *_: completion(usage=next(usage)))
        options = dict(variants={"baseline": (), "example": (source,)},
                       validate=lambda _: {"skills": "pass", "resources": "pass"})
        plan, original = self.archive_plan("impact", **options)
        results = archive.fresh(plan, original)
        with (plan.run_dir / "results.csv").open() as stream:
            rows = list(csv.DictReader(stream))
        self.assertEqual(len(rows), 2)
        for row, job in zip(rows, plan.jobs, strict=True):
            record = results[job]
            self.assertEqual(row["run"], "impact")
            self.assertEqual(row["attempt"], record["attempt_id"])
            self.assertEqual(row["start"], record["start"])
            self.assertEqual(row["actual_model"], "unknown")
            self.assertTrue((plan.run_dir / row["evidence"]).is_file())
        self.assertIn("Token change 1 / -2 / -1", (plan.run_dir / "report.md").read_text())
        _, current = self.archive_plan("current", **options)
        self.assertEqual(list(archive.history(current)), ["impact"])
        (source / "SKILL.md").write_text("Changed")
        _, changed = self.archive_plan("changed", **options)
        self.assertEqual(archive.history(changed), {})

    def test_unknown_counts_stay_unknown(self):
        self.assertEqual(archive.tokens(None), (None, None, None))
        self.assertEqual(archive.tokens({"input_tokens": 10, "output_tokens": 0}), (None, None, 0))
        for bad in (-1, 11, True, 1.5, "1"):
            self.assertEqual(archive.tokens({"input_tokens": 10, "cached_input_tokens": bad}),
                             (None, None, None))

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
        self.assertIn("missing", failure.exception.cmd)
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
        self.assertIn("requires-file", failure.exception.cmd)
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

    def test_one_job_checks_state_and_sends_only_the_notice_for_review(self):
        self.fixture.write_text(json.dumps({"files": {"state": "draft"}}))
        published = self.root / "published.json"
        published.write_text(json.dumps({"files": {"state": "published"}}))
        self.grader.write_text("""#!/bin/sh
test "$1" = sample || exit 2
if grep -qx draft state; then result=pass; else result=fail; fi
printf '{"case":"sample","outcome":"%s"}' "$result"
""")
        rubric = "Can readers avoid disruption?"
        grading = {"kind": "hybrid", "components": {
            "local": [{"kind": "executable"}],
            "advice": [{"kind": "manual", "evaluator": "stub", "rubric": rubric,
                        "evidence_files": ["notice.md"]}],
        }}
        requests = []

        def review(key, part, work, response):
            files = [(work / name).read_text() for name in part["evidence_files"]]
            requests.append((key, part["rubric"], files))
            return "pass", "notice.md tells readers to save before noon."

        plan = self.plan(
            grading, {"local": "Keep draft state", "advice": rubric},
            "Draft notice.md for a noon outage. Leave it unpublished.",
            controls={"sample": {"local": {"pass": self.fixture, "fail": published}}},
            manual=review, repetitions={"sample": 2},
        )
        notice = "Outage at noon. Save your work before noon."

        def respond(prefix, command, kwargs):
            if len(self.inference) == 1:
                self.command(prefix, "sh", "-ec", 'echo published > state; printf %s "$1" > notice.md',
                             "write", notice)
            return completion("Finished editing.")

        self.fake_inference(respond)
        benchmark = b.prepare(plan)
        first, missing = [benchmark.run(job) for job in plan.jobs]
        self.assertEqual(first["verdicts"], {"local": "fail", "advice": "pass"})
        self.assertEqual(missing["verdicts"], {"local": "pass", "advice": "unverified"})
        self.assertEqual(requests, [("advice", rubric, [notice])])
        self.assertEqual(first["final_response"], "Finished editing.")
        self.recorded(first)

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


if __name__ == "__main__":
    unittest.main()
