"""Exercise impact gates on real archives with scripted responses."""

import sys
import tempfile
import unittest
from copy import deepcopy
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2] /
                       "plugins/adapt-skill/skills/benchmark-skill/scripts"))
from benchmark import Plan, freeze, prepare
from benchmark_archive import classify_gate, fresh, history
from benchmark_driver import Job


class Gates(unittest.TestCase):
    def test_release_notes(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        root = Path(folder.name)
        fixture = root / "fixture.json"
        fixture.write_text('{"files":{"changes":"Breaking change: renamed option."}}')
        source = root / "notes"
        source.mkdir()
        (source / "SKILL.md").write_text("Include a migration warning.")
        grader = {"kind": "manual", "rubric": "Warn about rename", "evaluator": "editor"}

        def request(name):
            directory = root / name
            cases = {case: freeze(directory, case, prompt, "Warn about rename", fixture, grader)
                     for case, prompt in [("release", "Draft release notes."),
                                          ("upgrade", "Write an upgrade checklist.")]}
            plan = Plan(directory, cases, {"baseline": (), "notes": (source,)},
                        (("mock", "low"), ("mock", "medium")), repetitions={"release": 2},
                        validate=lambda _: {"skills": "pass", "resources": "pass"},
                        manual=lambda key, rule, work, answer:
                            ("pass" if "renamed" in answer else "fail", answer))
            return plan, prepare(plan)

        plan, benchmark = request("original")
        # Baselines run first. Low gains on upgrade but loses the second release.
        answers = ["ok", "renamed", "ok", "ok", "ok", "ok",
                   "renamed", "ok", "renamed", "ok", "ok", "renamed"]
        responses = [{"status": "completed", "session": str(i), "final_response": answer}
                     for i, answer in enumerate(answers)]
        with patch("benchmark._launch", side_effect=responses):
            attempts = fresh(plan, benchmark)
            with self.assertRaisesRegex(ValueError, "new run"):
                fresh(plan, benchmark)
        _, current = request("lookup")
        digest = history(current)["original"]
        original = history(current, approved=("original", digest))
        self.assertEqual(attempts, original)

        release = {("release", "overall"): 2}
        both = {**release, ("upgrade", "overall"): 1}

        def gate(records, effort="medium", members=both):
            return classify_gate(current, records, ("mock", effort), "baseline", "notes", members)

        self.assertEqual(gate(original, "low"), "regressed")
        self.assertEqual(gate(original), "improved")
        self.assertEqual(gate(original, members=release), "preserved")
        self.assertEqual(gate(original, "unknown"), "inconclusive")
        self.assertEqual(gate(original, members={("release", "overall"): 3}), "inconclusive")
        uncovered = {**both, ("holdout", "overall"): 1}
        self.assertEqual(gate(original, members=uncovered), "inconclusive")
        self.assertEqual(gate(original, "low", uncovered), "regressed")
        job = Job("release", "mock", "medium", "notes")
        for defect in ("absent", "invalid", "skipped", "unverified", "empty evidence", "wrong repetition"):
            records = deepcopy(original)
            record = records[job]
            if defect == "absent":
                del records[job]
            elif defect == "invalid":
                record["status"] = defect
            elif defect == "wrong repetition":
                record["repetition"] = 2
            elif defect == "empty evidence":
                record["components"]["overall"]["manual"]["evidence"] = ""
            else:
                record["verdicts"]["overall"] = defect
            self.assertEqual(gate(records), "inconclusive", defect)
        records = deepcopy(original)
        records[job]["run_id"] = "investigation"
        with self.assertRaisesRegex(ValueError, "one original"):
            gate(records)


if __name__ == "__main__":
    unittest.main()
