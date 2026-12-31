"""Exercise planning and original reuse without live inference."""

import sys
import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] /
                       "plugins/adapt-skill/skills/benchmark-skill/scripts"))
from benchmark import Plan, freeze, prepare
from benchmark_archive import fresh, history
from benchmark_budget import Budget, launches, select_cases


class Scheduling(unittest.TestCase):
    def setUp(self):
        self.draft = Plan(
            Path("unused"), dict.fromkeys(("a", "b", "c")),
            {"old": ("before",), "new": ("after",)},
            (("model", "low"), ("model", "medium")), repetitions={"a": 2},
        )
        self.groups = [(("a", "b"), 90), (("c",), 20)]

    def choose(self, jobs, seconds):
        return select_cases(
            self.draft, self.groups, remaining=Budget(jobs, seconds),
            final=Budget(16, 110), investigation=Budget(4, 30),
        )

    def test_priority_and_exact_fit(self):
        self.assertEqual(self.choose(32, 230), ("a", "b"))
        self.assertEqual(self.choose(36, 250), ("a", "b", "c"))
        self.assertEqual(len(self.draft.jobs), 16)

    def test_either_limit_defers_the_whole_group(self):
        self.assertEqual(self.choose(31, 250), ("c",))
        self.assertEqual(self.choose(36, 229), ("c",))
        self.assertEqual(self.choose(20, 140), ())

    def test_unfunded_reserves_stop_planning(self):
        for limits in [(19, 140), (20, 139)]:
            with self.assertRaisesRegex(ValueError, "reserves"):
                self.choose(*limits)

    def test_reject_ambiguous_costs(self):
        for cases, seconds in [(("a",), 10), (("a", "a"), 10), (("x",), 10),
                               (("a", "b", "c"), 0)]:
            self.groups = [(cases, seconds)]
            with self.assertRaises(ValueError):
                self.choose(40, 300)
        with self.assertRaises(ValueError):
            Budget(-1, 0)

    def test_zero_launches_still_allows_full_original(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            fixture = root / "fixture.json"
            fixture.write_text('{"files": {"note": "Draft"}}')
            grader = {"kind": "manual", "rubric": "Check note", "evaluator": "reviewer"}

            def request(directory):
                cases = {
                    key: freeze(directory, key, f"Review {key}.", "Reads note", fixture, grader)
                    for key in ("a", "b")
                }
                return Plan(directory, cases, {"baseline": ()}, (("mock", "low"),),
                            manual=lambda *_: ("pass", "Read the note."))

            original = request(root / "original")
            result = {"status": "completed", "session": "offline", "final_response": "Draft"}
            with patch("benchmark._launch", return_value=result):
                records = fresh(original, prepare(original))

            with patch("benchmark._launch", side_effect=AssertionError("unexpected launch")):
                plan = request(root / "current")
                current = prepare(plan)
                offers = history(current)
                self.assertEqual(list(offers), ["original"])
                reused = history(current, approved=("original", offers["original"]))
                self.assertEqual(reused, records)
                self.assertEqual({job.case for job in reused}, {"a", "b"})
                self.assertFalse((plan.run_dir / "started").exists())

                # Only a fresh alternative would shrink the scope.
                for jobs, expected in [(0, ()), (1, ("a",))]:
                    selected = select_cases(
                        plan, [(("a",), 10), (("b",), 10)], remaining=Budget(jobs, 60),
                        final=Budget(0, 0), investigation=Budget(0, 0),
                    )
                    self.assertEqual(selected, expected)
                    self.assertEqual(plan.jobs, current.jobs)

    def test_charge_launches_even_when_execution_fails(self):
        first = {
            "a": {"status": "completed"},
            "b": {"status": "invalid", "phase": "execution"},
            "c": {"status": "invalid", "phase": "setup"},
        }
        self.assertEqual(launches(first), 2)
        self.assertEqual(launches({}), 0)
        self.assertEqual(self.choose(33 - launches(first), 250), ("c",))


if __name__ == "__main__":
    unittest.main()
