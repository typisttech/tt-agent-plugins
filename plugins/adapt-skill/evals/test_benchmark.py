"""Run with python3 -B evals/test_benchmark.py. No live calls."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/adapt-skill/scripts"))
import benchmark as b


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

    def test_grader_changes(self):
        a = self.freeze("first")
        self.assertEqual(a, self.freeze("same"))
        (self.checks / "dependency").write_text("changed")
        other = self.freeze("changed")
        self.assertNotEqual(a["grader_sha256"], other["grader_sha256"])
        self.assertNotEqual(a["input_sha256"], other["input_sha256"])
        self.assertEqual(a["fixture_sha256"], other["fixture_sha256"])
        self.assertFalse((self.root / "first/checks/sample/dependency").exists())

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
        b.preflight(*args)
        (installed / "reference.md").write_text("stale")
        with self.assertRaisesRegex(ValueError, "installation differs"):
            b.preflight(*args)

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
            b.launch(prepared)
            launch.assert_called_once()
            self.assertEqual(b.grade(prepared, self.root / "run", cases), "pass")
            (self.root / "run/checks/sample/verify").write_text("changed")
            self.assertEqual(b.grade(prepared, self.root / "run", cases), "invalid")
            (prepared[0].work / "SKILL.md").write_text("unexpected")
            with self.assertRaises(ValueError):
                b.launch(prepared)
            launch.assert_called_once()


if __name__ == "__main__":
    unittest.main()
