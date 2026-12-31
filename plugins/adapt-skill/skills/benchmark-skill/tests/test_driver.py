"""Exercise planning and pruning without preparing jobs or calling Codex."""

import sys
import unittest
from dataclasses import FrozenInstanceError, replace
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from benchmark import Plan
from benchmark_driver import Job, baseline_passes, jobs, prune


class FakeBenchmark:
    def __init__(self, jobs, criteria, results=None):
        self.jobs = jobs
        self.rules = {case: dict.fromkeys(keys, ()) for case, keys in criteria.items()}
        self.results = results or {}
        self.calls = []

    def run(self, job):
        self.calls.append(job)
        return self.results.get(
            replace(job, active=None),
            completed(**dict.fromkeys(job.active, "pass")),
        )


def completed(**verdicts):
    return {"status": "completed", "verdicts": verdicts}


class DriverTests(unittest.TestCase):
    def test_plan_expands_in_order_and_jobs_are_frozen(self):
        plan = Plan(
            Path("run"), {"repeated": {}, "single": {}},
            {"rev.1": (Path("pin"),), "baseline": ()},
            (("m", "high"), ("m", "low")), {"repeated": 2},
        )
        first = (
            Job("repeated", "m", "high", "rev.1"), Job("repeated", "m", "high", "rev.1", 2),
            Job("repeated", "m", "high"), Job("repeated", "m", "high", repetition=2),
            Job("single", "m", "high", "rev.1"), Job("single", "m", "high"),
        )
        self.assertEqual(plan.jobs, first + tuple(replace(job, effort="low") for job in first))
        with self.assertRaises(FrozenInstanceError):
            plan.jobs[0].active = ("one",)

    def test_current_baseline_requirements_apply_to_every_attempt(self):
        for risk, count in (("routine", 3), ("subtle", 5), ("high", 10)):
            members = {str(i): ("key", str(i)) for i in range(count)}
            plan = Plan(Path("run"), dict.fromkeys(members), {"baseline": ()},
                        (("m", "low"), ("m", "high"), ("n", "high")), {"0": 2})
            attempts = {job: completed(key="pass") for job in plan.jobs}
            self.assertTrue(baseline_passes(plan, attempts, risk, members))
            duplicate = dict(members, **{"0": ("key", "1")})
            self.assertFalse(baseline_passes(plan, attempts, risk, duplicate))
            for job in (plan.jobs[1], plan.jobs[-1]):
                for verdict in ("fail", "skipped", "unverified"):
                    with self.subTest(risk=risk, job=job, verdict=verdict):
                        changed = {**attempts, job: completed(key=verdict)}
                        self.assertFalse(baseline_passes(plan, changed, risk, members))
                missing = attempts.copy()
                del missing[job]
                self.assertFalse(baseline_passes(plan, missing, risk, members))

    def test_bad_matrix_inputs_are_rejected(self):
        plan = Plan(Path("run"), {"case": {}}, {"baseline": ()}, (("model", "low"),))
        for changes in (
            {"cases": {}},
            {"cases": {"../case": {}}},
            {"pairs": ()},
            {"pairs": (("model", "low"), ("model", "low"))},
            {"pairs": (("model", ""),)},
            {"variants": {}},
            {"variants": {"baseline": ("pin",)}},
            {"variants": {"version": ()}},
            {"variants": {"../version": ("pin",)}},
            {"variants": {"a\\b": ("pin",)}},
            {"variants": {"version": ("pin", Path("./pin"))}},
            {"repetitions": {"unknown": 2}},
            {"repetitions": {"case": True}},
            {"repetitions": {"case": 0}},
        ):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                jobs(replace(plan, **changes))

    def test_mixed_pruning_resolves_baselines_before_matched_variants(self):
        plan = Plan(
            Path("run"), {"prune": {}, "impact": {}, "redundant": {}},
            {"old": ("pin-old",), "baseline": (), "new": ("pin-new",)},
            (("a", "low"), ("b", "high")), {"prune": 2},
        )
        first = Job("prune", "a", "low")
        later = Job("prune", "b", "high")
        regression = Job("impact", "b", "high", "new")
        benchmark = FakeBenchmark(
            plan.jobs,
            {"prune": ("keep", "gap", "removable"), "impact": ("keep",), "redundant": ("keep",)},
            {first: completed(keep="fail", removable="pass"), regression: completed(keep="fail")},
        )
        rows = dict(prune(plan, benchmark, pruning_cases=("prune", "redundant")))
        planned = sorted(plan.jobs, key=lambda job: job.variant != "baseline")
        self.assertEqual(list(rows), planned)
        calls = {replace(job, active=None): job.active for job in benchmark.calls}
        self.assertEqual(calls[first], ("keep", "gap", "removable"))
        self.assertEqual(calls[replace(first, repetition=2)], calls[first])
        self.assertEqual(calls[later], ("gap", "removable"))
        self.assertEqual(rows[first], {"keep": "fail", "gap": "unverified", "removable": "pass"})
        self.assertEqual(rows[later]["keep"], "skipped")
        self.assertEqual(rows[regression], {"keep": "fail"})
        for job in planned:
            if job.case == "impact":
                self.assertEqual(calls[job], ("keep",))
            elif job.variant != "baseline" and job.case == "prune":
                self.assertEqual(calls[job], ("keep", "gap", "removable"))
                self.assertEqual(rows[job]["removable"], "pass")
            elif job.variant != "baseline":
                self.assertEqual(calls[job], ("keep",))
        self.assertEqual(
            [replace(job, active=None) for job in benchmark.calls],
            [job for job in planned if job in calls],
        )

    def test_distinct_case_thresholds_for_combined_pruning(self):
        for risk, count, compare in (
            ("routine", 2, True), ("routine", 3, False),
            ("subtle", 4, True), ("subtle", 5, False),
            ("high", 10, True),  # Approval remains with the user.
        ):
            with self.subTest(risk=risk, count=count):
                cases = {f"case{i}": {} for i in range(count)}
                plan = Plan(
                    Path("run"), cases, {"baseline": (), "new": ("pin",)},
                    (("a", "low"), ("b", "low")), {"case0": 5},
                )
                members = {case: ("key", case) for case in cases}
                benchmark = FakeBenchmark(plan.jobs, {case: ("key",) for case in cases})
                rows = prune(plan, benchmark, pruning_cases=cases, groups=[(risk, members)])
                for job, row in rows:
                    if job.variant == "new":
                        self.assertEqual(row["key"], "pass" if compare else "skipped")

    def test_shared_criterion_retained_across_cases_on_failure_or_gap(self):
        cases = {"a": {}, "b": {}, "c": {}}
        plan = Plan(
            Path("run"), cases, {"baseline": (), "new": ("pin",)},
            (("m", "low"), ("m", "high")),
        )
        members = {"a": "x", "b": "y", "c": "z"}
        for verdict in ("fail", "unverified"):
            with self.subTest(verdict=verdict):
                benchmark = FakeBenchmark(
                    plan.jobs, {case: (key,) for case, key in members.items()},
                    {Job("b", "m", "low"): completed(y=verdict)},
                )
                group = {case: (key, case) for case, key in members.items()}
                rows = dict(prune(plan, benchmark, pruning_cases=cases, groups=[("routine", group)]))
                for case, key in members.items():
                    expected = "skipped" if verdict == "fail" else "pass"
                    self.assertEqual(rows[Job(case, "m", "high")][key], expected)
                    for effort in ("low", "high"):
                        self.assertEqual(rows[Job(case, "m", effort, "new")][key], "pass")

    def test_rewording_cannot_add_a_pass_or_hide_a_failure(self):
        for scenarios, verdict, compare in (
            (("a", "b", "a"), "pass", True),
            (("a", "b", "c", "a"), "fail", True),
            (("a", "b", "c", "a"), "pass", False),
        ):
            with self.subTest(scenarios=scenarios, verdict=verdict):
                members = {str(i): ("x", name) for i, name in enumerate(scenarios)}
                plan = Plan(
                    Path("run"), {case: {} for case in members},
                    {"baseline": (), "new": ("pin",)}, (("m", "low"),),
                )
                benchmark = FakeBenchmark(
                    plan.jobs, {case: ("x",) for case in members},
                    {Job(str(len(members) - 1), "m", "low"): completed(x=verdict)},
                )
                rows = prune(plan, benchmark, pruning_cases=members, groups=[("routine", members)])
                for job, row in rows:
                    if job.variant == "new":
                        self.assertEqual(row["x"], "pass" if compare else "skipped")

    def test_invalid_groups_fail_before_launch(self):
        plan = Plan(Path("run"), {"a": {}}, {"baseline": ()}, (("m", "low"),))
        group = ("routine", {"a": ("x", "s")})
        for groups in (
            [("unknown", {"a": "x"})], [("routine", {})], [group, group],
            [("routine", {"a": ("x", "")})], [("routine", {"a": "xy"})],
            [("routine", {"b": ("x", "s")})], [("routine", {"a": ("other", "s")})],
        ):
            with self.subTest(groups=groups):
                benchmark = FakeBenchmark(plan.jobs, {"a": ("x",)})
                with self.assertRaises(ValueError):
                    prune(plan, benchmark, pruning_cases={"a"}, groups=groups)
                self.assertEqual(benchmark.calls, [])

    def test_invalid_evidence_keeps_criterion_active_until_verified_failure(self):
        plan = Plan(
            Path("run"), {"case": {}}, {"baseline": ()},
            (("a", "low"), ("b", "low"), ("c", "low")),
        )
        invalid, failed, skipped = (Job("case", model, "low") for model in ("a", "b", "c"))
        benchmark = FakeBenchmark(
            plan.jobs,
            {"case": ("criterion",)},
            {
                invalid: {"status": "invalid", "verdicts": {"criterion": "fail"}},
                failed: completed(criterion="fail"),
            },
        )
        rows = dict(prune(plan, benchmark, pruning_cases={"case"}))
        self.assertEqual(rows[invalid], {"criterion": "unverified"})
        self.assertEqual(rows[failed], {"criterion": "fail"})
        self.assertEqual(rows[skipped], {"criterion": "skipped"})
        self.assertEqual(
            benchmark.calls, [replace(job, active=("criterion",)) for job in (invalid, failed)]
        )

    def test_revision_impact_uses_all_criteria_without_baseline(self):
        plan = Plan(Path("run"), {"case": {}}, {"old": ("one",), "new": ("two",)}, (("a", "low"),))
        benchmark = FakeBenchmark(
            plan.jobs, {"case": ("first", "second")}, {plan.jobs[0]: completed(first="fail")}
        )
        rows = prune(plan, benchmark)
        self.assertEqual(rows[1], (plan.jobs[1], {"first": "pass", "second": "pass"}))
        self.assertEqual([job.active for job in benchmark.calls], [("first", "second")] * 2)

    def test_invalid_pruning_scope_is_rejected_before_any_run(self):
        plan = Plan(Path("run"), {"case": {}}, {"baseline": ()}, (("m", "high"),))
        for candidate, case in (
            (plan, "missing"), (replace(plan, variants={"installed": ("pin",)}), "case"),
        ):
            benchmark = FakeBenchmark(candidate.jobs, {"case": ("key",)})
            with self.subTest(case=case), self.assertRaisesRegex(ValueError, "pruning"):
                prune(candidate, benchmark, pruning_cases=(case,))
            self.assertEqual(benchmark.calls, [])

    def test_removed_configuration_is_rejected_before_any_run(self):
        plan = Plan(
            Path("run"), {"case": {}}, {"baseline": (), "installed": ("pin",)},
            (("a", "low"), ("b", "high")),
        )
        benchmark = FakeBenchmark(plan.jobs, {"case": ("key",)})
        plan.pairs = plan.pairs[:1]

        with self.assertRaisesRegex(ValueError, "prepared schedule"):
            prune(plan, benchmark, pruning_cases=("case",))
        self.assertEqual(benchmark.calls, [])


if __name__ == "__main__":
    unittest.main()
