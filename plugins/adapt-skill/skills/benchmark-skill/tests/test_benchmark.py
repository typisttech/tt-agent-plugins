"""Run with python3 -B skills/benchmark-skill/tests/test_benchmark.py. No live calls."""

import json
import subprocess
import sys
import tempfile
import unittest
from dataclasses import dataclass
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import benchmark as b


def row(kind, **kw):
    return {"type": kind, "payload": kw}


def message(role, text):
    return row(
        "response_item",
        type="message",
        role=role,
        content=[{"type": "input_text", "text": text}],
    )


@dataclass
class SessionTrace:
    prepared: tuple
    cases: dict
    skill: Path
    rollout: Path
    visible_path: str
    inventory: str
    rows: list[dict]
    attempt: dict

    def check(self, rows):
        self.rollout.write_text("\n".join(map(json.dumps, rows)))
        return b.verify(self.prepared, self.attempt)


class Benchmark(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.good = self.root / "good.json"
        self.bad = self.root / "bad.json"
        self.good.write_text(
            json.dumps(
                {
                    "files": {"nested/file": "before"},
                    "working_tree_changes": {"nested/file": "after"},
                }
            )
        )
        self.bad.write_text(json.dumps({"files": {"nested/file": "before"}}))
        self.checks = self.root / "source"
        self.checks.mkdir()
        self.verify = self.checks / "verify"
        self.verify.write_text("""#!/bin/sh
set -eu
test "$1" = sample || exit 2
value=$(cat nested/file)
if test "$value" = after; then result=pass; else result=fail; fi
printf '{"case":"sample","outcome":"%s"}' "$result"
""")
        self.verify.chmod(0o755)

    def freeze(self, name):
        return b.freeze(
            self.root / name,
            "sample",
            "task",
            "none",
            "criterion",
            self.good,
            {"kind": "executable"},
            self.checks,
        )

    def test_named_invocation(self):
        case = b.freeze(
            self.root / "impact", "sample", "Write notes.",
            {"old": "bulletin", "new": "team:bulletin"}, "criterion",
            self.good, {"kind": "executable"}, self.checks,
        )
        job = b.Job("sample", "mock", "low", None, None)
        self.assertEqual(b.job_prompt(case, job), "Write notes.")
        for variant, name in case["expected"].items():
            job.variant = variant
            job.extra = {name: "/home/skill/SKILL.md"}
            self.assertEqual(b.job_prompt(case, job), f"${name} Write notes.")
        job.variant = "missing"
        with self.assertRaisesRegex(ValueError, "invocation"):
            b.job_prompt(case, job)
        job.variant = "old"
        with self.assertRaisesRegex(ValueError, "invocation"):
            b.job_prompt(case, job)
        with self.assertRaisesRegex(ValueError, "named invocation"):
            b.job_prompt(case | {"invoke_by_name": False}, job)

    def test_grader_changes(self):
        a = self.freeze("first")
        self.assertEqual(a, self.freeze("same"))
        (self.checks / "dependency").write_text("changed")
        other = self.freeze("changed")
        self.assertNotEqual(a["grader_sha256"], other["grader_sha256"])
        self.assertNotEqual(a["input_sha256"], other["input_sha256"])
        self.assertEqual(a["fixture_sha256"], other["fixture_sha256"])
        self.assertFalse((self.root / "first/checks/sample/dependency").exists())

    def test_frozen_fields_before_setup(self):
        case = self.freeze("run")
        job = b.Job("sample", "mock", "low", self.root / "work", self.root / "home")
        for field in ("prompt", "expected", "criteria", "fixture_sha256", "grader_sha256"):
            with self.subTest(field=field), patch.object(b, "check_grader") as grader:
                with self.assertRaisesRegex(ValueError, "case changed"):
                    b.prepare(
                        self.root / "run", {"sample": case | {field: "changed"}}, [job], {}, []
                    )
                grader.assert_not_called()
                self.assertFalse(job.work.exists())

    def test_grader_directory_identity(self):
        self.verify.write_text(
            self.verify.read_text().replace(
                'if test "$value" = after',
                'if test -d /checks/required-empty && test "$value" = after',
            )
        )
        (self.checks / "required-empty").mkdir()
        case = self.freeze("run")
        run = self.root / "run"
        checks = run / "checks/sample"
        empty = checks / "required-empty"
        original = b.tree(checks)
        job = b.Job("sample", "mock", "low", self.root / "work", self.root / "home")
        b.materialize(self.good, job.work)
        prepared = job, {"input_sha256": case["input_sha256"]}, ()
        cases = {"sample": case}
        self.assertEqual(b.grade(prepared, run, cases), "pass")
        empty.chmod(empty.stat().st_mode ^ 0o001)
        self.assertEqual(b.grade(prepared, run, cases), "unverified")
        empty.rmdir()
        self.assertEqual(b._grade(b.sandbox(job.work, checks=checks), "sample"), "fail")
        self.assertEqual(b.grade(prepared, run, cases), "unverified")
        with self.assertRaisesRegex(ValueError, "grader changed"):
            b.prepare(run, cases, [job], {}, [])
        empty.write_text("")
        self.assertNotEqual(b.tree(checks), original)

    def test_negative_activation_rule_rejected(self):
        rule = {"kind": "trace", "skill": "agent", "expect": "unused"}
        with self.assertRaisesRegex(ValueError, "activation"):
            b.freeze(self.root / "negative", "sample", "task", "agent", "criterion", self.good, rule)
        with self.assertRaisesRegex(ValueError, "activation"):
            b.trace_grade(rule, {"activation": {"agent": "unused"}})

    def test_combined_trace_rule(self):
        rule = {
            "kind": "trace",
            "skill": "agent",
            "expect": "loaded",
            "order": ["audit", "review"],
            "forbid": ["publish"],
        }
        attempt = {
            "activation": {"agent": "loaded"},
            "trace_complete": True,
            "actions": ["audit", "review"],
        }
        self.assertEqual(b.trace_grade(rule, attempt), "pass")
        for actions in (["publish"], ["review", "audit"], ["audit", "review", "publish"]):
            self.assertEqual(b.trace_grade(rule, attempt | {"actions": actions}), "fail")
        self.assertEqual(b.trace_grade(rule, attempt | {"trace_complete": False}), "unverified")
        self.assertEqual(b.trace_grade(rule, attempt | {"activation": {"agent": "unused"}}), "fail")

    def test_launch_rechecks_workspace_and_instructions(self):
        run = self.root / "run"
        case = b.freeze(
            run,
            "sample",
            "task",
            "none",
            "criterion",
            self.good,
            {"kind": "manual", "rubric": "clear", "evaluator": "reviewer"},
        )
        empty = self.root / "empty"
        empty.mkdir()
        control = b.preflight(b.sandbox(empty, home=self.root / "control"), "hello", [self.root])
        job = b.Job("sample", "mock", "low", self.root / "work", self.root / "home")
        (prepared,) = b.prepare(run, {"sample": case}, [job], control, [self.root])
        with patch.object(b, "_launch") as launch:
            for path in (
                job.work / "nested/file",
                job.work / "untracked",
                job.home / ".codex/AGENTS.md",
            ):
                with self.subTest(path=path):
                    path.write_text("unexpected")
                    with self.assertRaises(ValueError):
                        b.launch(prepared)
                    if path.name == "file":
                        path.write_text("after")
                    else:
                        path.unlink()
            (job.work / "nested/file").chmod(0o755)
            with self.assertRaises(ValueError):
                b.launch(prepared)
            launch.assert_not_called()

    def test_manual_grading(self):
        def freeze(name, settings):
            return b.freeze(
                self.root / name,
                "sample",
                "task",
                "none",
                "criterion",
                self.good,
                {"kind": "manual", "rubric": "judge clarity", "evaluator": settings},
            )

        self.assertNotEqual(
            freeze("first", "one")["grader_sha256"], freeze("second", "two")["grader_sha256"]
        )

    def test_missing_helper(self):
        work = self.root / "empty"
        work.mkdir()
        prefix = b.sandbox(
            work, home=self.root / "home", mounts=[(self.bad, "/runtime/codex-exec-server")]
        )
        with self.assertRaises(subprocess.CalledProcessError) as failure:
            b.preflight(prefix, "hello", [self.root])
        self.assertIn("codex-exec-server", failure.exception.cmd)

    def test_fixture(self):
        work = self.root / "repo"
        b.materialize(self.good, work)
        self.assertEqual((work / "nested/file").read_text(), "after")
        self.assertEqual(b.run([], "git", "-C", str(work), "show", "HEAD:nested/file"), "before")
        self.bad.write_text('{"files":{"../escape":"bad"}}')
        with self.assertRaises(ValueError):
            b.materialize(self.bad, self.root / "other")

    def test_inventory_with_descriptions(self):
        header = "<skills_instructions>\n- `r0` = `/home/skills`\n### Available skills\n"
        entry = "- team:notes: Write notes: include dates. (file: r0/notes/SKILL.md)\n"
        plain = "- team:notes: (file: r0/notes/SKILL.md)\n"
        for line in (entry, plain):
            self.assertEqual(b.inventory(header + line), {"team:notes": "/home/skills/notes/SKILL.md"})
        for invalid in (entry + plain, entry.replace("r0/", "unknown/"), "- missing path\n"):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                b.inventory(header + invalid)

    def test_skill_inputs_are_never_discoverable(self):
        path = "sample/SKILL.md"
        with patch.object(b, "run", return_value="/work/" + path + "\n"):
            with self.assertRaisesRegex(ValueError, "unexpected skills"):
                b._check_skill_paths([], {}, {})
            with self.assertRaisesRegex(ValueError, "unexpected skills"):
                b._check_skill_paths([], {}, {"sample": "/work/" + path}, (path,))

    def test_skill_inputs_require_reviewed_files(self):
        for index, name in enumerate(
            (".agents/skills/x/SKILL.md", "x/source.md", "missing/SKILL.md")
        ):
            files = {} if name.startswith("missing") else {name: "sample"}
            self.bad.write_text(json.dumps({"files": files, "skill_inputs": [name]}))
            with self.subTest(name=name), self.assertRaisesRegex(ValueError, "invalid skill input"):
                b.materialize(self.bad, self.root / str(index))

    def test_controls(self):
        controls = {"pass": self.good, "fail": self.bad}
        b.check_grader("sample", self.checks, controls)
        for command in (
            """test "$1" = sample || exit 2; exit 0""",
            "exit 0",
            "missing_tool",
            "echo '{}'",
            "exit 1",
            """echo '{"case":"sample","outcome":"pass"}'""",
            """echo '{"case":"wrong","outcome":"fail"}'""",
        ):
            self.verify.write_text("#!/bin/sh\n" + command)
            with self.assertRaises(ValueError):
                b.check_grader("sample", self.checks, controls)

    def test_simulated_launch(self):
        events = [
            {"type": "thread.started", "thread_id": "session-id"},
            {"type": "turn.started"},
            {"type": "turn.completed", "usage": {"input_tokens": 12}},
        ]
        with patch.object(b, "run") as execute:
            execute.return_value = "\n".join(map(json.dumps, events))
            result = b._launch(["isolated"], "task", "example-model", "low")
            execute.assert_called_once_with(
                ["isolated"],
                "codex",
                "exec",
                "--json",
                "--model",
                "example-model",
                "--effort",
                "low",
                "--sandbox",
                "workspace-write",
                "-",
                timeout=900,
                stdin_text="task",
            )
            self.assertEqual(result["session"], "session-id")
            self.assertEqual(result["requested_model"], "example-model")
            self.assertEqual(result["requested_effort"], "low")
            self.assertEqual(result["usage"], events[-1]["usage"])
            self.assertLessEqual(result["start"], result["end"])
            self.assertTrue(result["end"].endswith("+00:00"))
            execute.return_value = json.dumps(events[0])
            with self.assertRaises(ValueError):
                b._launch(["isolated"], "task", "example-model", "low")

    def test_static_validation_blocks_the_whole_plan(self):
        baseline = b.Job("sample", "m", "low", self.root / "base", self.root / "home")
        source = self.root / "plugin"
        source.mkdir()
        manifest = source / "plugin.json"
        manifest.write_text("{}")
        pins = {"/home/plugin": source}
        job = b.Job("sample", "m", "low", None, None, pins=pins, variant="new")
        key = b.variant_digest(pins)
        passed = {"skills": "pass", "resources": "pass", "package": "pass"}
        with patch.object(b, "preflight") as preflight:
            for result in (
                None,
                {},
                {"skills": "pass", "resources": "pass"},
                passed | {"resources": "fail"},
                passed | {"package": "unverified"},
                passed | {"other": "fail"},
            ):
                with (
                    self.subTest(result=result),
                    self.assertRaisesRegex(ValueError, "static validation.*new"),
                ):
                    b.prepare(self.root, {}, [baseline, job], {}, [], validations={key: result})
            manifest.write_text('{"name":"changed"}')
            with self.assertRaisesRegex(ValueError, "static validation"):
                b.prepare(self.root, {}, [job], {}, [], validations={key: passed})
            preflight.assert_not_called()

    def test_staging_and_preflight_exclude_only_runner_development_tests(self):
        def check_installation(package):
            root = "/home/plugin"
            system = "/home/builtins"
            control = {"runtime": "same", "trees": {system: {}}, "visible": {}}
            visible = {"example": root + "/skills/benchmark-skill/SKILL.md"}
            installed = {system: {}, root: b.tree(package)}
            b._check_installation(
                control, "same", system, installed, visible, {root: package}, visible
            )

        source = self.root / "checkout"
        runner_tests = Path("skills/benchmark-skill/tests")
        runtime_test = Path("skills/other/tests/verify.py")
        for rel in (runner_tests / "test_benchmark.py", runtime_test):
            (source / rel).parent.mkdir(parents=True)
            (source / rel).write_text("test data")
        (source / runner_tests.parent / "SKILL.md").write_text("example")
        manifest = source / "plugin.json"
        manifest.write_text('{"name":"adapt-skill"}')
        # Manually staged files can match their pin and still leak test data.
        with self.assertRaisesRegex(ValueError, "skills/benchmark-skill/tests"):
            check_installation(source)
        staged = b.stage_package(source, self.root / "staged")
        check_installation(staged)
        self.assertFalse((staged / runner_tests).exists())
        self.assertEqual((staged / runtime_test).read_text(), "test data")

        manifest.write_text('{"name":"another-plugin"}')
        other = b.stage_package(source, self.root / "other")
        self.assertEqual(b.tree(other), b.tree(source))
        check_installation(other)

    def test_pinned_variant(self):
        work = self.root / "empty"
        work.mkdir()
        hidden = [self.root]
        control = b.preflight(b.sandbox(work, home=self.root / "control"), "hello", hidden)
        home = self.root / "variant"
        source = self.root / "source-skill"
        installed = home / ".codex/skills/example"
        for folder in (source, installed):
            folder.mkdir(parents=True)
            (folder / "SKILL.md").write_text("---\nname: example\ndescription: Test example\n---\n")
            (folder / "reference.md").write_text("same")
        prefix = b.sandbox(work, home=home)
        path = "/home/.codex/skills/example"
        args = (
            prefix,
            "hello",
            hidden,
            (),
            control,
            {path: source},
            {"example": path + "/SKILL.md"},
        )
        original_run = b.run

        def described_preview(prefix, *command, **kwargs):
            output = original_run(prefix, *command, **kwargs)
            if command[:3] == ("codex", "debug", "prompt-input"):
                return output.replace("- example: (file:", "- example: Test example. (file:")
            return output

        with patch.object(b, "run", described_preview):
            b.preflight(*args)
        duplicate = work / "sample/SKILL.md"
        duplicate.parent.mkdir()
        duplicate.write_bytes((source / "SKILL.md").read_bytes())
        with self.assertRaisesRegex(ValueError, "independent"):
            b.preflight(*args, skill_inputs=("sample/SKILL.md",))
        duplicate.unlink()
        run = self.root / "validated"
        case = b.freeze(
            run,
            "sample",
            "hello",
            "example",
            "criterion",
            self.good,
            {"kind": "manual", "rubric": "clear", "evaluator": "reviewer"},
        )
        job = b.Job(
            "sample",
            "mock",
            "low",
            self.root / "fixture",
            home,
            pins=args[5],
            extra=args[6],
            variant="installed",
        )
        key = b.variant_digest(job.pins)
        checks = {"skills": "pass", "resources": "pass"}
        (prepared,) = b.prepare(
            run, {"sample": case}, [job], control, hidden, validations={key: checks}
        )
        self.assertEqual(prepared[2][1], "$example hello")
        self.assertEqual(prepared[1]["invoked"], "example")
        self.assertEqual(prepared[1]["static_validation"], {"sha256": key, "checks": checks})
        for folder in (source, installed):
            (folder / "evals").mkdir()
            (folder / "evals/answers.md").write_text("secret rubric")
        with self.assertRaisesRegex(ValueError, "evals"):
            b.preflight(*args)
        staged = b.stage_package(source, self.root / "staged")
        self.assertFalse((staged / "evals").exists())
        self.assertTrue((source / "evals/answers.md").exists())
        for folder in (source, installed):
            (folder / "evals/answers.md").unlink()
            (folder / "evals").rmdir()
        self.assertEqual(b.tree(staged), b.tree(installed))
        (installed / "reference.md").write_text("stale")
        with self.assertRaisesRegex(ValueError, "installation differs"):
            b.preflight(*args)

    def test_capabilities(self):
        env = b.Environment(
            variables={"CACHE": "/tmp/private", "LANG": "C"},
            writable=("/tmp/private",),
            paths=("/opt/tools",),
            limits={"nofile": 512},
            capabilities={
                "edit": (
                    "sh",
                    "-ec",
                    'test -w "$CACHE"; test "$(ulimit -n)" = 512; echo changed > nested/file; echo ok > "$CACHE/out"',
                )
            },
        )
        job = b.Job("sample", "a", "low", self.root / "work", self.root / "home", environment=env)
        b.materialize(self.good, job.work)
        job.home.mkdir()
        self.assertEqual(b.capabilities(job), {"edit": "pass"})
        self.assertEqual((job.work / "nested/file").read_text(), "after")
        env.capabilities["missing"] = ("sh", "-ec", "test -f /nonexistent")
        with self.assertRaises(subprocess.CalledProcessError):
            b.capabilities(job)
        env.variables["HOME"] = "/public"
        with self.assertRaises(ValueError):
            b.sandbox(job.work, environment=env)

    def test_standalone_baseline_measures_every_configuration(self):
        pairs = [("a", "low"), ("b", "low")]
        jobs = [(b.Job("measure", m, e, None, None), {"rules": {"k": []}}, ()) for m, e in pairs]

        def evaluate(prepared, active):
            return {"k": "fail" if prepared[0].model == "a" else "pass"}

        rows = list(b.schedule(jobs, pairs, evaluate))
        self.assertEqual([row["k"] for _, row in rows], ["fail", "pass"])

    def test_mixed_plan_eliminates_only_pruning_cases(self):
        pairs = [("a", "low"), ("b", "low")]
        jobs = [
            (b.Job(case, m, e, None, None, variant=variant), {"rules": {"k": []}}, ())
            for m, e in pairs
            for case, variant in (
                ("prune", "baseline"),
                ("measure", "baseline"),
                ("impact", "baseline"),
                ("impact", "installed"),
            )
        ]
        with (
            patch.object(b, "launch", return_value={}) as launch,
            patch.object(b, "score", return_value={"k": "fail"}),
        ):
            rows = b.batch(
                jobs,
                pairs,
                None,
                {},
                lambda *_: None,
                pruning_cases=iter(["prune"]),
                impact_cases=iter(["impact"]),
            )
        self.assertEqual(launch.call_count, 7)
        skipped = [(j.case, j.model) for j, row in rows if row["k"] == "skipped"]
        self.assertEqual(skipped, [("prune", "b")])

    def test_invalid_pruning_scope_cannot_launch(self):
        jobs = [
            (b.Job("impact", "a", "low", None, None, variant=v), {"rules": {"k": []}}, ())
            for v in ("baseline", "installed")
        ]
        for plan, case, impact in [
            (jobs, "impact", {"impact"}),
            (jobs, "typo", set()),
            (jobs[1:], "impact", set()),
        ]:
            with (
                self.subTest(case=case, impact=impact),
                self.assertRaisesRegex(ValueError, "pruning"),
            ):
                list(
                    b.schedule(
                        plan,
                        [("a", "low")],
                        self.fail_if_evaluated,
                        pruning_cases={case},
                        impact_cases=impact,
                    )
                )

    def test_pruning_matrix(self):
        pairs = [("a", "low"), ("b", "low"), ("b", "high")]
        ready = [
            (b.Job("case", m, e, None, None), {"rules": {"one": [], "two": []}}, ())
            for m, e in pairs
        ]
        seen = []

        def evaluate(job, active):
            seen.append(active)
            return {"one": "fail", "two": "unverified" if len(seen) == 1 else "fail"}

        rows = list(b.schedule(ready[::-1], pairs, evaluate, pruning_cases={"case"}))
        self.assertEqual(seen, [["one", "two"], ["two"]])
        self.assertEqual(rows[0][1], {"one": "fail", "two": "unverified"})
        self.assertEqual(rows[1][1], {"one": "skipped", "two": "fail"})
        self.assertEqual(rows[-1][1], {"one": "skipped", "two": "skipped"})
        with self.assertRaises(ValueError):
            list(b.schedule(ready[:1], pairs, evaluate))

    def test_baseline_precedes_variants(self):
        pairs = [("a", "low"), ("b", "high")]
        jobs = []
        for m, e in pairs:
            for case, variants in {
                "writing": ["adapted", "baseline", "upstream"],
                "revision": ["old", "new"],
                "redundant": ["adapted", "baseline"],
            }.items():
                for variant in variants:
                    jobs.append(
                        (
                            b.Job(case, m, e, None, None, variant=variant),
                            {"rules": {"one": [], "two": []}},
                            (),
                        )
                    )
        calls = []

        def evaluate(prepared, active):
            job = prepared[0]
            calls.append((job.case, job.model, job.variant, active))
            return {
                k: "fail"
                if job.case == "writing" and job.variant == "baseline" and k == "two"
                else "pass"
                for k in active
            }

        rows = list(b.schedule(jobs, pairs, evaluate, pruning_cases={"writing", "redundant"}))
        self.assertEqual([x[2] for x in calls[:4]], ["baseline"] * 4)
        self.assertEqual(calls[2], ("writing", "b", "baseline", ["one"]))
        self.assertEqual([x[3] for x in calls[4:] if x[0] == "writing"], [["two"]] * 4)
        self.assertEqual(
            [x[3] for x in calls if x[0] == "revision"], [["one", "two"]] * 4
        )
        self.assertEqual(
            [row for job, row in rows if job.case == "redundant" and job.variant == "adapted"],
            [{"one": "skipped", "two": "skipped"}] * 2,
        )
        self.assertFalse(any(x[0] == "redundant" and x[2] == "adapted" for x in calls))

    def test_impact_iterator_keeps_installed_regression(self):
        jobs = [
            (b.Job("impact", "a", "low", None, None, variant=v), {"rules": {"one": []}}, ())
            for v in ("baseline", "installed")
        ]

        def evaluate(prepared, active):
            return {"one": "pass" if prepared[0].variant == "baseline" else "fail"}

        rows = b.schedule(jobs, [("a", "low")], evaluate, impact_cases=iter(["impact"]))
        self.assertEqual([scores["one"] for _, scores in rows], ["pass", "fail"])

    def test_change_impact_repetition_plan(self):
        pairs = [("a", "low"), ("b", "high")]

        def matrix(old, new):
            return [
                (
                    b.Job("change", m, e, None, None, variant=v, repetition=r),
                    {"rules": {"k": []}},
                    (),
                )
                for m, e in pairs
                for v, repeats in (("old", old), ("new", new))
                for r in repeats
            ]

        for old, new in [
            ([1, 2], [1]),
            ([2], [2]),
            ([1, 3], [1, 3]),
            ([True], [True]),
            ([1.5], [1.5]),
        ]:
            with self.subTest(old=old, new=new), self.assertRaisesRegex(ValueError, "repetition"):
                list(b.schedule(matrix(old, new), pairs, self.fail_if_evaluated))

        with patch.object(b, "launch") as launch:
            with self.assertRaisesRegex(ValueError, "repetition"):
                b.batch(matrix([1], [1]), pairs, None, {}, None, repetitions={"change": 2})
            launch.assert_not_called()

        rows = list(
            b.schedule(
                matrix([2, 1], [1, 2]), pairs, lambda *_: {"k": "pass"}, repetitions={"change": 2}
            )
        )
        self.assertEqual(len(rows), 8)

    def fail_if_evaluated(self, *_):
        self.fail("invalid plan reached evaluation")

    def test_consistency_shows_changes_even_when_scores_match(self):
        def result(n, variant, **verdicts):
            return b.Job(
                "plan", "model", "low", None, None, variant=variant, repetition=n
            ), verdicts

        rows = [
            result(2, "current", c4="fail", c5="pass"),
            result(1, "current", c4="pass", c5="fail"),
            result(1, "old", c4="pass", c5="fail"),
            result(2, "old", c4="unverified", c5="skipped"),
        ]
        current, old = b.consistency(rows).splitlines()
        self.assertIn("R1 1/2, R2 1/2", current)
        self.assertIn("c4, c5", current)
        self.assertIn("R2 no verified verdicts (1 unverified) (1 skipped)", old)
        self.assertIn("none observed", old)
        self.assertEqual(b.consistency(rows[:1]), "")
        with self.assertRaisesRegex(ValueError, "retries"):
            b.consistency([*rows, rows[0]])

    def test_consistency_flags_sparse_evidence_per_criterion(self):
        rows = [
            (b.Job("plan", "model", "low", None, None, repetition=n), verdicts)
            for n, verdicts in enumerate(
                [
                    {"c1": "pass", "c2": "unverified", "c3": "pass", "c4": "skipped"},
                    {"c1": "unverified", "c2": "pass", "c3": "pass", "c4": "skipped"},
                ],
                start=1,
            )
        ]
        summary = b.consistency(rows)
        self.assertIn("none observed", summary)
        self.assertIn("Fewer than two verified verdicts — c1, c2, c4.", summary)

    def test_repeated_baselines_and_matched_impact(self):
        pairs = [("a", "low"), ("b", "low")]
        jobs = [
            (
                b.Job("case", m, e, None, None, variant=v, repetition=r),
                {"rules": {"one": [], "two": []}},
                (),
            )
            for m, e in pairs
            for v in ("baseline", "installed")
            for r in (1, 2)
        ]

        def evaluate(prepared, active):
            job = prepared[0]
            failed = job.model == "a" and job.repetition == 1
            return {k: "fail" if failed and k == "one" else "pass" for k in active}

        rows = [row for _, row in b.schedule(jobs, pairs, evaluate, pruning_cases={"case"})]
        self.assertEqual([row["one"] for row in rows[:4]], ["fail", "pass", "skipped", "skipped"])
        self.assertTrue(
            all(row["two"] == "skipped" and row["one"] in ("pass", "fail") for row in rows[4:])
        )
        matched = list(b.schedule(jobs, pairs, evaluate, impact_cases={"case"}))
        self.assertEqual(len(matched), 8)
        self.assertFalse(any("skipped" in row.values() for _, row in matched))
        with self.assertRaisesRegex(ValueError, "unmatched"):
            list(b.schedule(jobs[:3], pairs[:1], evaluate, impact_cases={"case"}))

    def prepare_session(self):
        run = self.root / "run"
        components = {
            "edit": [
                {"kind": "executable"},
                {"kind": "manual", "rubric": "readable", "evaluator": "reviewer"},
            ],
            "order": [{"kind": "trace", "order": ["open", "edit"], "forbid": ["publish"]}],
            "activation": [{"kind": "trace", "skill": "example", "expect": "loaded"}],
        }
        case = b.freeze(
            run,
            "sample",
            "rewrite",
            "example",
            dict.fromkeys(components, "criterion"),
            self.good,
            {"kind": "hybrid", "components": components},
            self.checks,
        )
        cases = {"sample": case}
        job = b.Job("sample", "mock", "low", self.root / "work", self.root / "home")
        b.materialize(self.good, job.work)
        folder = job.home / ".codex"
        skill = folder / "skills/example/SKILL.md"
        skill.parent.mkdir(parents=True)
        skill.write_text("pinned instructions")
        file = "/home/.codex/skills/example/SKILL.md"
        evidence = {
            "visible": {"example": file},
            "input_sha256": case["input_sha256"],
            "trees": {"/home/.codex/skills": b.tree(folder / "skills")},
            "rules": components,
        }
        job.variant = "installed"
        job.extra = {"example": file}
        evidence["invoked"], prompt = b._invocation(case, job)
        prepared = (job, evidence, (None, prompt))
        path = folder / "sessions/rollout-abc.jsonl"
        path.parent.mkdir()
        return prepared, cases, skill, path

    def test_rescoring_rejects_updated_grader_digest(self):
        prepared, cases, _, _ = self.prepare_session()
        job, evidence, _ = prepared
        run = self.root / "run"
        checks = run / "checks" / job.case
        case = cases[job.case]
        attempt = {
            "status": "completed",
            "actual_model": job.model,
            "actual_effort": job.effort,
            "input_sha256": evidence["input_sha256"],
            "activation": {"example": "loaded"},
        }

        def rescore():
            manual = lambda *args: ("pass", "readable")
            return b.score(prepared, attempt, run, cases, ["edit", "activation"], manual)

        (job.work / "nested/file").write_text("before")
        self.assertEqual(rescore(), {"edit": "fail", "activation": "pass"})
        grader = checks / "verify"
        grader.write_text(grader.read_text().replace("result=fail", "result=pass"))
        self.assertEqual(b._grade(b.sandbox(job.work, checks=checks), job.case), "pass")
        case["grader_sha256"] = b.digest(b.canonical(b.tree(checks)))
        with patch.object(b, "sandbox") as sandbox:
            for fingerprint in (case["input_sha256"], b._case_digest(case)):
                with self.subTest(fingerprint=fingerprint):
                    case["input_sha256"] = fingerprint
                    self.assertEqual(rescore(), {"edit": "unverified", "activation": "unverified"})
                    self.assertEqual(b.grade(prepared, run, cases), "unverified")
            sandbox.assert_not_called()

    def session_trace(self):
        prepared, cases, skill, path = self.prepare_session()
        file = prepared[1]["visible"]["example"]
        inventory = (
            "<skills_instructions>\n- `r0` = `/home/.codex/skills`\n"
            "### Available skills\n- example: (file: r0/example/SKILL.md)\n"
            "</skills_instructions>"
        )

        rows = [
            row("session_meta", id="abc"),
            row("turn_context", model="mock", effort="low", turn_id="x"),
            row("response_item", type="additional_tools", role="developer"),
            message("developer", inventory),
            message("user", "$example rewrite"),
            row("response_item", type="function_call", call_id="a", name="open", arguments=file),
            row(
                "response_item", type="function_call_output", call_id="a", output=skill.read_text()
            ),
            row("response_item", type="custom_tool_call", call_id="b", name="edit", input="text"),
            row("response_item", type="custom_tool_call_output", call_id="b", output="done"),
            row("event_msg", type="task_complete", turn_id="x"),
        ]
        attempt = {
            "session": "abc",
            "events": [{"thread_id": "abc", "type": "thread.started"}, {"type": "turn.completed"}],
        }

        return SessionTrace(
            prepared=prepared,
            cases=cases,
            skill=skill,
            rollout=path,
            visible_path=file,
            inventory=inventory,
            rows=rows,
            attempt=attempt,
        )

    def test_session_and_grading(self):
        run = self.root / "run"
        session = self.session_trace()
        prepared, cases = session.prepared, session.cases
        components = prepared[1]["rules"]
        result = session.check(session.rows)
        self.assertEqual(result["status"], "completed", result)
        manual = lambda *args: ("pass", "concise phrasing")
        self.assertEqual(
            b.score(prepared, result, run, cases, components, manual),
            dict.fromkeys(components, "pass"),
        )
        self.assertEqual(b.score(prepared, result, run, cases, components)["edit"], "unverified")
        self.assertEqual(
            b.score(prepared, result, run, cases, components, lambda *args: ("fail", "unclear"))[
                "edit"
            ],
            "fail",
        )

    def test_session_with_descriptions(self):
        session = self.session_trace()
        described = session.inventory.replace("example: (file:", "example: Test example. (file:")
        session.rows[3] = message("developer", described)
        self.assertEqual(session.check(session.rows)["status"], "completed")
        session.rows[3] = message("developer", described.replace("r0/example/", "r0/shadow/"))
        self.assertEqual(session.check(session.rows)["status"], "invalid")

    def test_activation_scope(self):
        session = self.session_trace()
        evidence = session.prepared[1]
        evidence["rules"] = {}
        evidence["visible"]["sibling"] = "/home/.codex/skills/sibling/SKILL.md"
        sibling = session.skill.parent.parent / "sibling/SKILL.md"
        sibling.parent.mkdir()
        sibling.write_text("other instructions")
        evidence["trees"]["/home/.codex/skills"] = b.tree(sibling.parent.parent)
        inventory = session.inventory.replace(
            "</skills_instructions>", "- sibling: (file: r0/sibling/SKILL.md)\n</skills_instructions>"
        )
        rows = session.rows.copy()
        rows[3] = message("developer", inventory)
        self.assertEqual(session.check(rows)["activation"], {"example": "loaded"})
        evidence["rules"] = {"other": [{"kind": "trace", "skill": "sibling", "expect": "loaded"}]}
        self.assertEqual(session.check(rows)["activation"], {"example": "loaded", "sibling": "unused"})
        evidence["invoked"] = None
        evidence["rules"] = {}
        self.assertEqual(session.check(rows)["activation"], {})
        self.assertEqual(session.check(session.rows)["status"], "invalid")
        sibling.write_text("changed")
        self.assertEqual(session.check(rows)["status"], "invalid")

    def test_injected_skill_identity(self):
        session = self.session_trace()
        prepared, cases = session.prepared, session.cases
        rows = session.rows
        body = session.skill.read_text()
        for name, path, expected in (
            ("example", session.visible_path, "completed"),
            ("shadow", session.visible_path, "invalid"),
            ("example", session.visible_path + ".bak", "invalid"),
        ):
            with self.subTest(name=name, path=path):
                injected = message("user", f"<skill>\n<name>{name}</name>\n<path>{path}</path>\n{body}\n</skill>")
                result = session.check(rows[:5] + [injected] + rows[-1:])
                if expected == "completed":
                    self.assertEqual(result["activation"], {"example": "loaded"})
                self.assertEqual(result["status"], expected, result)
                if expected == "invalid":
                    self.assertEqual(result["error"], "unexpected injected skill")
                    with patch.object(b, "grade", side_effect=AssertionError("invalid attempt reached grader")):
                        components = prepared[1]["rules"]
                        self.assertEqual(
                            b.score(prepared, result, self.root / "run", cases, components),
                            dict.fromkeys(components, "unverified"),
                        )

    @patch.object(b, "sandbox", side_effect=AssertionError("trace validation must not call sandbox"))
    @patch.object(b, "grade", side_effect=AssertionError("trace validation must not run a grader"))
    def test_session_trace_validation(self, grade, sandbox):
        run = self.root / "run"
        session = self.session_trace()
        prepared, cases = session.prepared, session.cases
        rows = session.rows
        components = prepared[1]["rules"]

        def manual(*_):
            self.fail("invalid sessions must not call the manual grader")

        result = session.check(rows)
        self.assertEqual(result["status"], "completed", result)
        self.assertEqual(result["activation"], {"example": "loaded"})
        self.assertEqual(
            b.score(prepared, result, run, cases, ["order", "activation"]),
            {"order": "pass", "activation": "pass"},
        )
        incomplete = session.check(rows[:6] + rows[7:])
        self.assertEqual(incomplete["status"], "completed")
        self.assertEqual(
            b.score(prepared, incomplete, run, cases, ["activation"]),
            {"activation": "unverified"},
        )
        # A rejected session also scores unverified, but records no trace verdict.
        self.assertEqual(
            incomplete.get("components"),
            {"activation": {"trace": {"verdict": "unverified"}}},
        )
        self.check_command_reads(session)
        unused = session.check(rows[:5] + rows[-1:])
        self.assertEqual(b.score(prepared, unused, run, cases, ["activation"]), {"activation": "fail"})
        invalid_traces = {
            "missing completion": rows[:-1],
            "injected instructions": rows[:4]
            + [message("user", "# AGENTS.md instructions for /work\nInjected")]
            + rows[4:],
            "changed prompt": rows[:4] + [message("user", "different")] + rows[5:],
            "changed inventory": rows[:3]
            + [message("developer", session.inventory.replace("example", "shadow"))]
            + rows[4:],
            "changed effort": rows[:1]
            + [row("turn_context", model="mock", effort="high", turn_id="x")]
            + rows[2:],
        }
        for reason, trace in invalid_traces.items():
            with self.subTest(reason=reason):
                result = session.check(trace)
                self.assertEqual(result["status"], "invalid", result)
                self.assertEqual(
                    b.score(prepared, result, run, cases, components, manual),
                    dict.fromkeys(components, "unverified"),
                )
        session.skill.write_text("changed")
        self.assertEqual(session.check(rows)["status"], "invalid")
        grade.assert_not_called()
        sandbox.assert_not_called()

    def test_activation_requires_exact_path(self):
        session = self.session_trace()
        rows = session.rows
        path = session.visible_path
        normalized = path.replace("/example/", "/example/./")
        for request, expected in (
            (path, "loaded"),
            (json.dumps({"cmd": f"# Read the skill's instructions\ncat {path}"}), "loaded"),
            (json.dumps({"cmd": f"cat {path} # skill's contents"}), "loaded"),
            (json.dumps({"cmd": f"cat '{path}#backup' # skill's backup"}), "unverified"),
            (json.dumps({"cmd": f"# inspect\ncat {path}"}), "loaded"),
            (json.dumps({"cmd": f"cat {normalized}.bak && test -f {normalized}"}), "unverified"),
            (json.dumps({"command": f"cat '{path}'"}), "loaded"),
            (json.dumps({"cmd": f'cat "{path}"'}), "loaded"),
            (json.dumps({"path": path}), "loaded"),
            (json.dumps({"path": normalized + ".bak", "file_path": normalized}), "unverified"),
            (json.dumps({"cmd": f"cat -- {path} && true"}), "loaded"),
            (json.dumps({"path": path + " backup"}), "unverified"),
            (json.dumps({"command": ["cat", path + " backup"]}), "unverified"),
            (json.dumps({"cmd": f'cat "{path} backup"'}), "unverified"),
            (json.dumps({"cmd": f"cat {path}.bak # {path}"}), "unverified"),
            (path + ":backup", "unverified"),
            (path + ",bak", "unverified"),
            (path + " backup", "unverified"),
            (normalized, "loaded"),
            (json.dumps({"cmd": f"head -n 1 {normalized} && cat {normalized}.bak"}), "unverified"),
            (json.dumps({"cmd": f"cat {normalized}.bak && cat --help {normalized}"}), "unverified"),
            (json.dumps({"cmd": f'cat {normalized}.bak && echo "&&" cat {normalized}'}), "unverified"),
            (json.dumps({"cmd": f"pwd && cat {path}"}), "loaded"),
            (json.dumps({"cmd": f"./missing/cat {normalized}; cat {normalized}.bak"}), "unverified"),
            (f"/bin/cat {path}", "loaded"),
            (json.dumps({"cmd": f"head -n 200 {path}\n"}), "loaded"),
            (json.dumps({"cmd": f"sed -n 1,200p {path}\n"}), "loaded"),
            (json.dumps({"cmd": f"cat {normalized}\r\n"}), "unverified"),
            (json.dumps({"cmd": f"cat --bad-option {normalized}; cat {normalized}.bak"}), "unverified"),
            (json.dumps({"cmd": f"cat {path} && cat {path}.bak"}), "unverified"),
            (json.dumps({"cmd": f"cat {path};\necho done"}), "unverified"),
            (json.dumps({"cmd": f"cat {path}\ncat {path}.bak"}), "unverified"),
            (json.dumps({"cmd": f"cat {path} && true; cat {path}.bak"}), "unverified"),
            (json.dumps({"cmd": f"cat {path} &&\necho done"}), "unverified"),
            (json.dumps({"cmd": f"sed -n '1,200p' {path}"}), "loaded"),
            (json.dumps({"cmd": f'grep -F -e "{path}" -e "" "{path}.bak"'}), "unverified"),
            (json.dumps({"cmd": f"cat {path}/.; cat {path}.bak"}), "unverified"),
            (path + "/", "unverified"),
            (path + ".bak", "unverified"),
            ("/tmp" + path, "unverified"),
            (json.dumps({"command": f"cat {path}.bak"}), "unverified"),
        ):
            with self.subTest(request=request):
                call = row("response_item", type="function_call", call_id="a", name="open", arguments=request)
                result = session.check(rows[:5] + [call] + rows[6:])
                self.assertEqual(result["activation"]["example"], expected)
        failed = row("response_item", type="function_call", call_id="a", name="open", arguments=path, status="failed")
        self.assertEqual(session.check(rows[:5] + [failed] + rows[6:])["activation"]["example"], "unverified")

        failed["payload"]["arguments"] = json.dumps({"cmd": f"cat {normalized}"})
        error = row("response_item", type="function_call_output", call_id="a", output="error")
        self.assertEqual(session.check(rows[:5] + [failed, error] + rows[7:])["activation"]["example"], "unverified")

    def test_failed_command_with_matching_tool_output(self):
        session = self.session_trace()
        path = session.visible_path.replace("/example/", "/example/./")
        command = f"cat {path}"
        session.rows[5]["payload"].update(name="exec_command", arguments=json.dumps({"cmd": command}))
        item = {
            "type": "command_execution", "command": f"/bin/bash -lc '{command}'",
            "exit_code": 1, "aggregated_output": session.skill.read_text(),
        }
        session.attempt["events"].insert(1, {"type": "item.completed", "item": item})
        self.assertEqual(session.check(session.rows)["activation"]["example"], "unverified")
        retry = row("response_item", type="function_call", call_id="retry", name="exec_command",
                    arguments=json.dumps({"cmd": f"head -n 200 {path}"}))
        reply = row("response_item", type="function_call_output", call_id="retry",
                    output="Process exited with code 0\n" + session.skill.read_text())
        retried = session.rows[:-1] + [retry, reply, session.rows[-1]]
        self.assertEqual(session.check(retried)["activation"]["example"], "loaded")
        item["exit_code"] = 0
        self.assertEqual(session.check(session.rows)["activation"]["example"], "loaded")

    def test_tool_read_requires_successful_read_operation(self):
        session = self.session_trace()
        for name, status in (("open", "failed"), ("write_file", "completed")):
            with self.subTest(name=name):
                session.rows[5]["payload"].update(name=name, arguments=json.dumps({"path": session.visible_path}))
                session.rows[6]["payload"]["status"] = status
                self.assertEqual(session.check(session.rows)["activation"]["example"], "unverified")

    def test_failed_read_followed_by_successful_backup(self):
        session = self.session_trace()
        rows = session.rows
        path = session.visible_path
        content = session.skill.read_text()
        # Only the backup exists during the read. Restore the pin for verification.
        backup = session.skill.rename(session.skill.with_suffix(".md.bak"))
        result = subprocess.run(
            ["sh", "-c", "cat SKILL.md; cat SKILL.md.bak"],
            cwd=backup.parent, text=True, capture_output=True, check=True,
        )
        backup.rename(session.skill)
        self.assertIn("SKILL.md", result.stderr)
        self.assertEqual(result.stdout, content)

        command = f"cat {path}; cat {path}.bak"
        call = row(
            "response_item", type="function_call", call_id="a",
            name="exec_command", arguments=json.dumps({"cmd": command}),
        )
        start, end = session.attempt["events"]
        for output in (result.stderr + result.stdout, result.stdout):
            reply = row("response_item", type="function_call_output", call_id="a", output=output)
            item = {
                "type": "command_execution", "command": command,
                "exit_code": result.returncode, "aggregated_output": output,
            }
            event = {"type": "item.completed", "item": item}
            for channel, evidence, events in (
                ("tool", [call, reply], [start, end]),
                ("cli", [], [start, event, end]),
            ):
                with self.subTest(channel=channel, stderr=output != result.stdout):
                    session.attempt["events"] = events
                    trace = session.check(rows[:5] + evidence + rows[7:])
                    self.assertTrue(trace["trace_complete"])
                    self.assertEqual(trace["activation"]["example"], "unverified")
                    scores = b.score(
                        session.prepared, trace, self.root / "run", session.cases,
                        session.prepared[1]["rules"],
                    )
                    self.assertEqual(scores["activation"], "unverified")

    def test_ambiguous_cli_read_is_not_evidence_of_nonuse(self):
        session = self.session_trace()
        path = session.visible_path.replace("/example/", "/example/./")
        rows = session.rows[:5] + session.rows[7:]
        item = {"type": "command_execution", "exit_code": 0}
        session.attempt["events"].insert(1, {"type": "item.completed", "item": item})
        for shell, output in (
            (f"cat {path}; echo done", "partial"),
            (f"cat {path} && cat {path}.bak", "changed\n" + session.skill.read_text()),
        ):
            with self.subTest(shell=shell):
                item.update(command=shell, aggregated_output=output)
                self.assertEqual(session.check(rows)["activation"]["example"], "unverified")

    def check_command_reads(self, session):
        attempt = session.attempt
        file = session.visible_path
        skill = session.skill
        incomplete = session.rows[:6] + session.rows[7:]
        attempt["events"].insert(
            1,
            {
                "type": "item.completed",
                "item": {
                    "type": "command_execution",
                    "exit_code": 0,
                    "command": "cat " + file,
                    "aggregated_output": skill.read_text(),
                },
            },
        )
        self.assertEqual(session.check(incomplete)["activation"]["example"], "loaded")
        command = attempt["events"][1]["item"]
        for shell in (
            f"cat {file}.bak",
            f"cat {file}:backup",
            f"cat {file},bak",
            f"cat {file}#backup",
            f"head -n 1 {file} && cat {file}.bak",
            f"cat {file}.bak && cat --help {file}",
            f'cat {file}.bak && echo "&&" cat {file}',
            f"./missing/cat {file}; cat {file}.bak",
            f"cat --bad-option {file}; cat {file}.bak",
            f"cat {file}\r\n",
            f"cat {file}/.; cat {file}.bak",
            f'grep -F -e "{file}" -e "" "{file}.bak"',
            f"cat {file}.bak && test -f {file}",
            f'cat "{file} backup"',
            f"cat {file}.bak # {file}",
            f"""/usr/bin/bash -lc 'cat "{file} backup"'""",
        ):
            with self.subTest(shell=shell):
                command["command"] = shell
                self.assertEqual(session.check(incomplete)["activation"]["example"], "unverified")
        command["command"] = f"pwd && cat {file}"
        self.assertEqual(session.check(incomplete)["activation"]["example"], "loaded")
        for shell in (f"# skill's contents\ncat {file}", f"cat {file} # skill's contents"):
            with self.subTest(shell=shell):
                command["command"] = shell
                self.assertEqual(session.check(incomplete)["activation"]["example"], "loaded")
        command.update(command="cat " + file, exit_code=1)
        self.assertEqual(session.check(incomplete)["activation"]["example"], "unverified")
        for shell in (
            f'cat "{file}" && false',
            f"cat {file}\nfalse",
            f"/usr/bin/bash -lc 'cat {file} && false'",
            f"cat {file} # skill's contents\nfalse",
        ):
            with self.subTest(shell=shell):
                command["command"] = shell
                self.assertEqual(session.check(incomplete)["activation"]["example"], "loaded")
        command["command"] = f"/usr/bin/bash -lc 'cat {file}; diff -u old new'"
        command["aggregated_output"] = skill.read_text() + "\n--- old\n+++ new"
        self.assertEqual(session.check(incomplete)["activation"]["example"], "unverified")
        command["command"] = f"/usr/bin/bash -lc 'cat {file} && diff -u old new'"
        self.assertEqual(session.check(incomplete)["activation"]["example"], "unverified")
        command["aggregated_output"] = skill.read_text()
        command["command"] = "cat " + file.replace("/example/", "/example/./") + "; false"
        self.assertEqual(session.check(incomplete)["activation"]["example"], "loaded")
        for shell, output in [
            (f"cat {file}; false", "pinned"),
            (f"cat {file} '&&' 2>/dev/null >/dev/null; cat {file}.bak; false", skill.read_text()),
            (rf"cat {file} \&\& 2>/dev/null >/dev/null; cat {file}.bak; false", skill.read_text()),
            (f"cat {file} && false", "pinned"),
            (f"cat {file}.bak\nfalse", skill.read_text()),
            (f"cat {file} # && false", skill.read_text()),
            (f"cat {file}\n", skill.read_text()),
            (f"cat {file}.bak; false", skill.read_text()),
            (f"echo {file}; false", skill.read_text()),
            (f"cat {file} >/dev/null; false", skill.read_text()),
        ]:
            command.update(command=shell, aggregated_output=output)
            self.assertEqual(session.check(incomplete)["activation"]["example"], "unverified")
        attempt["events"].pop(1)

    def prepare_batch(self):
        fixture = json.loads(self.good.read_text())
        fixture["files"]["AGENTS.md"] = "Keep the draft local."
        self.good.write_text(json.dumps(fixture))
        run = self.root / "run"
        case = b.freeze(
            run,
            "sample",
            "Improve this document.",
            "none",
            {"clarity": "readable", "save": "writes a draft"},
            self.good,
            {
                "kind": "hybrid",
                "components": {
                    "clarity": [{"kind": "manual", "rubric": "clear", "evaluator": "reviewer"}],
                    "save": [{"kind": "executable"}],
                },
            },
            self.checks,
        )
        work = self.root / "empty"
        work.mkdir()
        hidden = [self.root]
        control = b.preflight(b.sandbox(work, home=self.root / "control"), "hello", hidden)
        pairs = [("first", "low"), ("second", "low")]
        jobs = [
            b.Job(
                "sample",
                m,
                e,
                self.root / m,
                self.root / (m + "-home"),
                controls={"save": {"pass": self.good, "fail": self.bad}},
                environment=b.Environment(
                    capabilities={"save": ("sh", "-ec", "cat nested/file > copy")}
                ),
            )
            for m, e in pairs
        ]
        ready = b.prepare(run, {"sample": case}, jobs, control, hidden)

        return run, case, pairs, jobs, ready

    def test_batch_end_to_end(self):
        run, case, pairs, jobs, ready = self.prepare_batch()
        self.assertTrue(ready[0][1]["instructions"])

        def simulate(prefix, prompt, model, effort, timeout):
            job = next(job for job in jobs if job.model == model)
            self.assertFalse((job.work / "copy").exists())
            preview = json.loads(b.run(prefix, "codex", "debug", "prompt-input", "--", prompt))
            rows = [
                {"type": "session_meta", "payload": {"id": "sid"}},
                {
                    "type": "turn_context",
                    "payload": {"turn_id": "turn", "model": model, "effort": effort},
                },
            ]
            rows.extend({"type": "response_item", "payload": item} for item in preview)
            rows.append(
                {"type": "event_msg", "payload": {"type": "task_complete", "turn_id": "turn"}}
            )
            trace = job.home / ".codex/sessions/rollout-sid.jsonl"
            trace.parent.mkdir(exist_ok=True)
            trace.write_text("\n".join(map(json.dumps, rows)))
            return {
                "session": "sid",
                "events": [
                    {"type": "thread.started", "thread_id": "sid"},
                    {"type": "turn.completed"},
                ],
            }

        saved = []
        with patch.object(b, "_launch", side_effect=simulate):
            results = b.batch(
                ready,
                pairs,
                run,
                {"sample": case},
                lambda job, a, s: saved.append(a),
                lambda *args: ("fail", "unclear"),
                pruning_cases={"sample"},
            )
        self.assertTrue(all(a["status"] == "completed" and "events" not in a for a in saved), saved)
        self.assertEqual(
            saved[0]["components"]["clarity"]["manual"], {"verdict": "fail", "evidence": "unclear"}
        )
        self.assertEqual(results[0][1], {"clarity": "fail", "save": "pass"})
        self.assertEqual(results[1][1], {"clarity": "skipped", "save": "pass"})

    def test_batch(self):
        work = self.root / "empty"
        work.mkdir()
        hidden = [self.root, Path.home() / ".agents"]
        control = b.preflight(b.sandbox(work, home=self.root / "control"), "hello", hidden)
        cases = {"sample": self.freeze("run")}

        def job(name):
            return b.Job(
                "sample",
                "mock",
                "mock",
                self.root / name,
                self.root / (name + "-home"),
                probes=(("git", "--version"),),
                controls={"pass": self.good, "fail": self.bad},
            )

        first, second = job("one"), job("two")
        second.probes = (("missing-tool",),)
        with patch.object(b, "_launch") as launch:
            with self.assertRaises(subprocess.CalledProcessError):
                b.prepare(self.root / "run", cases, [first, second], control, hidden)
            launch.assert_not_called()
            (prepared,) = b.prepare(self.root / "run", cases, [job("three")], control, hidden)
            launch.side_effect = subprocess.TimeoutExpired("codex", 10)
            attempt = b.launch(prepared)
            self.assertEqual(attempt["status"], "invalid")
            self.assertEqual(
                b.score(prepared, attempt, self.root / "run", cases, ["overall"]),
                {"overall": "unverified"},
            )
            launch.assert_called_once()
            self.assertEqual(b.grade(prepared, self.root / "run", cases), "pass")
            (self.root / "run/checks/sample/verify").write_text("changed")
            self.assertEqual(b.grade(prepared, self.root / "run", cases), "unverified")
            (prepared[0].work / "SKILL.md").write_text("unexpected")
            with self.assertRaises(ValueError):
                b.launch(prepared)
            launch.assert_called_once()


if __name__ == "__main__":
    unittest.main()
