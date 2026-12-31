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
from benchmark_budget import Budget, launches, planned_launches, select_cases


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

    def test_draft_judgments_multiply_by_every_scheduled_attempt(self):
        def select(limit, judgments):
            return select_cases(self.draft, self.groups, judgments=judgments,
                                remaining=Budget(limit, 200), final=Budget(0, 0),
                                investigation=Budget(0, 0))

        # Eight attempts for a each need two judges. Four for b need one each.
        self.assertEqual(select(31, {"a": 2, "b": 1}), ("c",))
        self.assertEqual(select(32, {"a": 2, "b": 1}), ("a", "b"))
        for counts in ({"a": -1}, {"a": True}, {"extra": 1}):
            with self.assertRaises(ValueError):
                select(100, counts)

    def test_frozen_agent_and_hybrid_costs(self):
        root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        fixture = root / "fixture"
        fixture.write_text('{"files":{}}')
        checks = root / "scripts"
        checks.mkdir()
        script = checks / "verify"
        script.write_text("#!/bin/sh\nexit 2\n")
        script.chmod(0o755)
        agent = {"kind": "manual", "evaluator": "agent", "rubric": "Review",
                 "model": "judge", "effort": "low"}
        hybrid = {"kind": "hybrid", "components": {
            "first": [{"kind": "executable"}, agent], "second": [agent],
            "third": [dict(agent, evaluator="human")],
        }}
        self.draft.run_dir = root
        self.draft.cases = {
            "a": freeze(root, "a", "Review", dict.fromkeys(hybrid["components"], "Check"),
                        fixture, hybrid, checks),
            "b": freeze(root, "b", "Review", "Check", fixture, agent),
            "c": freeze(root, "c", "Review", "Check", fixture, dict(agent, evaluator="human")),
        }
        # The existing reserves cost 20 launches. The first group costs another 32.
        self.assertEqual(planned_launches(self.draft, judgments={"a": 0}).total(), 36)
        self.assertEqual(self.choose(51, 300), ("c",))
        self.assertEqual(self.choose(52, 300), ("a", "b"))
        self.assertEqual(self.choose(56, 300), ("a", "b", "c"))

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
