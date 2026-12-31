"""Exercise the frozen scripts with trusted controls only."""

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from controls import controls
from suite import HERE, TASKS, freeze_case

sys.path.insert(0, str(HERE.parents[1] / "plugins/adapt-skill/skills/benchmark-skill/scripts"))
import benchmark


class GoGraders(unittest.TestCase):
    def test_review_with_pending_changes_in_runner(self):
        root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        case = "names-review"
        run = root / "runs" / "review"
        frozen = freeze_case(benchmark, run, case)
        plan = benchmark.Plan(run, {case: frozen}, {"baseline": ()}, (("mock", "low"),),
                              controls={case: controls(root, case)})
        benchmark.prepare(plan)
        env = json.loads((run / "environment.json").read_bytes())
        self.assertEqual(env["environments"][case]["controls"]["c"],
                         {"pass": "pass", "fail": "pass", "unknown": "pass"})

    def test_excluded_test_file_does_not_count(self):
        root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        case = "names-write"
        freeze_case(benchmark, root, case)
        work = root / "work"
        benchmark.materialize(controls(root, case)["a"]["pass"], work)
        (work / "parse_test.go").rename(work / "parse_windows_test.go")
        checks = root / "checks" / case
        part, = json.loads((checks / "grading.json").read_text())["components"]["a"]
        result = subprocess.check_output([checks / part["script"], case], cwd=work,
                                         env=dict(os.environ, GOOS="linux"))
        self.assertEqual(json.loads(result)["outcome"], "fail")

    def test_controls(self):
        root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        for case in TASKS:
            freeze_case(benchmark, root, case)
            checks = root / "checks" / case
            fixtures = controls(root, case)
            grading = json.loads((checks / "grading.json").read_text())
            for key, parts in grading["components"].items():
                part, = parts
                if part["kind"] == "manual":
                    continue
                script = checks / part["script"]
                with self.subTest(case=case, criterion=key):
                    unknown = subprocess.run([script, "unknown-" + case], capture_output=True)
                    self.assertEqual((unknown.returncode, unknown.stdout), (2, b""))
                    for outcome, fixture in fixtures[key].items():
                        work = root / "work"
                        benchmark.materialize(fixture, work)
                        result = subprocess.run([script, case], cwd=work, capture_output=True,
                                                env=dict(os.environ, GOCACHE=str(root / "cache")))
                        self.assertEqual(result.returncode, 0, result.stderr)
                        self.assertEqual(json.loads(result.stdout), {"case": case, "outcome": outcome})
                        shutil.rmtree(work)
