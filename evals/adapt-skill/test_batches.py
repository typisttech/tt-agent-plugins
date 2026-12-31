"""Offline behavior checks with real preparation and scripted inference."""

import csv
import json
import shutil
import subprocess
import tempfile
import threading
import unittest
from pathlib import Path
from unittest.mock import patch

from compare import comparison, b
from benchmark_archive import Interrupted, fresh, history
from benchmark_batches import diagnose
from benchmark_budget import Budget, launches, planned_launches
from benchmark_driver import baseline_passes


def success():
    return {"status": "completed", "session": "test", "final_response": "Same answer"}


def failed(message):
    return subprocess.CalledProcessError(1, "codex", stderr=message)


class Batches(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.fixture = self.root / "fixture"
        self.fixture.write_text('{"files":{"draft":"old"}}')
        self.calls = []
        self.command = b.run

    def request(self, name="run", *, cases=("one",), pairs=(("mock", "low"),),
                evaluator="human", **options):
        root = self.root / name
        rule = {"kind": "manual", "evaluator": evaluator, "rubric": "Did the draft change?"}
        if evaluator == "agent":
            rule.update(model="judge", effort="low")
        inputs = {key: b.freeze(root, key, key, "Change draft", self.fixture, rule) for key in cases}
        options.setdefault("manual", lambda *args, identity: ("pass", identity[1]))
        plan = b.Plan(root, inputs, {"baseline": ()}, pairs, **options)
        return plan, b.prepare(plan)

    def simulate(self, *outputs):
        responses = iter(outputs)

        def run(prefix, *args, **kwargs):
            if args[:2] != ("codex", "exec") or "--json" not in args:
                return self.command(prefix, *args, **kwargs)
            self.calls.append((kwargs["stdin_text"], args[args.index("--model") + 1], kwargs["timeout"]))
            response = next(responses)
            if isinstance(response, BaseException):
                raise response
            return '\n'.join(json.dumps(event) for event in (
                {"type": "thread.started", "thread_id": "session"},
                {"type": "turn.completed"},
            ))

        self.enterContext(patch.object(b, "run", side_effect=run))

    def test_failed_launch_counts_and_time_is_reserved(self):
        plan, prepared = self.request(repetitions={"one": 5})
        self.simulate(None, failed("opaque failure"), None)
        with self.assertRaises(Interrupted):
            fresh(plan, prepared, budget=Budget(3, 35))
        self.assertEqual(len(self.calls), 3)
        self.assertTrue(all(0 < timeout <= 30 for _, _, timeout in self.calls))
        summary = json.loads((plan.run_dir / "interrupted.json").read_bytes())
        self.assertEqual(summary["charged_or_reserved"], 3)
        jobs = summary["jobs"]
        self.assertEqual([j["repetition"] for j in jobs], [1, 2, 3, 4, 5])
        self.assertCountEqual([j["status"] for j in jobs[:3]], ["completed", "invalid", "completed"])
        self.assertEqual([j["status"] for j in jobs[3:]], ["unrun", "unrun"])
        self.assertEqual(summary["jobs"][1]["tokens"], [None] * 3)
        self.assertFalse((plan.run_dir / "complete.json").exists())
        self.assertFalse((self.root / "studies").exists())
        with self.assertRaises(ValueError):
            fresh(plan, prepared)

    def test_shared_failure_in_second_environment_blocks_fanout(self):
        env = b.Environment(variables={"EXAMPLE": "sensitive-value"},
                            probes=(("sh", "-c", "echo sensitive-value"),))
        plan, prepared = self.request(cases=("one", "two", "three"),
                                      environments={"two": env, "three": env})
        self.simulate(None, failed("401 Bearer sensitive-value"))
        with self.assertRaises(Interrupted):
            fresh(plan, prepared)
        self.assertEqual([case for case, *_ in self.calls], ["one", "two"])
        for path in plan.run_dir.rglob("*.json"):
            self.assertNotIn("sensitive-value", path.read_text())

    def test_preflight_requires_provider_and_variables(self):
        for index, env in enumerate((b.Environment(provider_url="https://secret@invalid"),
                                     b.Environment(required_variables=("UNSET",)))):
            with self.assertRaises(ValueError):
                self.request(str(index), environments={"one": env})

    def test_different_diagnostic_and_success_break_the_streak(self):
        plan, prepared = self.request(repetitions={"one": 6})
        self.simulate(failed("alpha"), failed("beta"), None, failed("beta"), failed("beta"))
        with self.assertRaisesRegex(Interrupted, "repeated"):
            fresh(plan, prepared, workers=1)
        self.assertEqual(len(self.calls), 5)

    def test_unsupported_stops_only_its_configuration(self):
        plan, prepared = self.request(pairs=(("a", "low"), ("b", "low")), repetitions={"one": 2})
        self.simulate(failed("model_not_found"), None, None)
        with self.assertRaises(Interrupted):
            fresh(plan, prepared)
        self.assertEqual([model for _, model, _ in self.calls], ["a", "b", "b"])

    def test_provider_cooldowns(self):
        for message, seconds in (
            ("429 Please try again in 1m30s", 90),
            ("429 Try again in 1h2m", 3720),
            ("429 Try again in 1h2m3s250ms", 3723.25),
            ("429 Retry-After: 500", 500),
            ("Rate limit exceeded, Retry-After: 500", 500),
            ("Rate limit exceeded, try again in 1 s 500 ms", 1.5),
            ("429 Try again in 2 mins", 120),
            ("429 Try again in 1.5 mins", 90),
            ("429 Try again in 1 hr 2 mins 3 secs", 3723),
            ("429 Try again in 2 fortnights", 60),
            ("429 Try again in 2 minutes 3.5 seconds", 123.5),
            ("429 Try again in 250ms", 0.25),
        ):
            with self.subTest(message=message):
                self.assertEqual(diagnose(message), {"category": "rate", "cooldown": seconds})
        self.assertEqual(diagnose("HTTP 503 Retry-After: 429")["category"], "infrastructure")
        self.assertEqual(diagnose("HTTP 503 try again in 1 s 429 ms")["category"], "infrastructure")
        self.assertEqual(diagnose("HTTP 500")["category"], "infrastructure")

    def test_retry_after_date(self):
        with patch("benchmark_batches.time.time", return_value=0):
            self.assertEqual(diagnose("429 Retry-After: Thu, 01 Jan 1970 00:02:00 GMT")["cooldown"], 120)
            self.assertEqual(diagnose("429 Retry-After: Thu Jan  1 00:02:00 1970")["cooldown"], 120)

    def test_quota_and_billing_override_rate_cooldown(self):
        self.assertEqual(diagnose("429 billing limit reached")["category"], "infrastructure")
        plan, prepared = self.request(repetitions={"one": 2})
        self.simulate(failed("429 insufficient_quota Retry-After: 7"), None)
        with patch("benchmark_batches.time.sleep") as wait, self.assertRaisesRegex(Interrupted, "infrastructure"):
            fresh(plan, prepared)
        wait.assert_not_called()
        self.assertEqual(len(self.calls), 1)

    def test_rate_waits_and_reduces_next_batch(self):
        plan, prepared = self.request(repetitions={"one": 4})
        self.simulate(failed("429 Retry-After: 7"), None, None, None)
        with patch("benchmark_batches.time.sleep") as wait:
            records = fresh(plan, prepared)
        wait.assert_called_once_with(7)
        self.assertEqual(launches(records), 4)
        self.assertEqual(len(self.calls), 4)

    def test_interruption_preserves_evidence_but_no_pass_coverage(self):
        members = {case: ("overall", case) for case in ("a", "b", "c")}
        plan, prepared = self.request(cases=members, pairs=(("a", "low"), ("b", "low")))
        self.simulate(None, None, None, KeyboardInterrupt())
        with self.assertRaises(KeyboardInterrupt):
            fresh(plan, prepared, workers=1)
        summary = json.loads((plan.run_dir / "interrupted.json").read_bytes())
        self.assertEqual(summary["charged_or_reserved"], 4)
        self.assertEqual(len(summary["attempts"]), 3)
        self.assertFalse((plan.run_dir / "complete.json").exists())
        _, lookup = self.request("lookup", cases=members, pairs=plan.pairs)
        self.assertFalse(history(lookup))

    def test_failure_retains_all_scenarios_and_skips_later_configuration(self):
        members = {case: ("overall", case) for case in ("a", "b", "c")}
        active = set()
        overlap = []

        def launch(prefix, prompt, *args):
            if active:
                overlap.append(prompt)
            active.add(prompt)
            try:
                work = Path(prefix[prefix.index("/work") - 1])
                (work / "draft").write_text(prompt)
                return success()
            finally:
                active.remove(prompt)

        def grade(key, rule, work, answer, *, identity):
            return ("fail" if (work / "draft").read_text() == "b" else "pass", identity[1])

        plan, prepared = self.request(cases=members, pairs=(("a", "low"), ("b", "low")),
                                      manual=grade)
        with patch("benchmark._launch", side_effect=launch):
            results = fresh(plan, prepared, pruning_cases=members, groups=[("routine", members)])
        self.assertEqual([job.model for job in results], ["a"] * 3)
        study = json.loads((self.root / "studies/run.json").read_bytes())
        self.assertEqual([row["verdicts"]["overall"] for row in study["jobs"]],
                         ["pass", "fail", "pass", "skipped", "skipped", "skipped"])
        self.assertFalse(overlap)
        self.assertFalse(baseline_passes(prepared, results, "routine", members))

    def test_no_time_to_launch(self):
        self.simulate()
        with self.assertRaises(Interrupted):
            fresh(*self.request(), budget=Budget(10, 5))
        self.assertFalse(self.calls)

    def test_case_timeout_does_not_stop_other_cases(self):
        self.simulate(subprocess.TimeoutExpired("codex", 1), subprocess.TimeoutExpired("codex", 1), None)
        records = fresh(*self.request(cases=("a", "b", "c")))
        self.assertEqual([r["status"] for r in records.values()], ["invalid", "invalid", "completed"])

        study = json.loads((self.root / "studies/run.json").read_bytes())
        self.assertEqual(study["jobs"][0]["status"], "invalid")
        self.assertEqual(study["jobs"][0]["verdicts"], {"overall": "unverified"})

    def test_study_collision_leaves_completed_original_intact(self):
        plan, prepared = self.request()
        path = self.root / "studies/run.json"
        path.parent.mkdir()
        path.write_text("existing")
        with patch("benchmark._launch", return_value=success()), self.assertRaises(FileExistsError):
            fresh(plan, prepared)
        self.assertEqual(path.read_text(), "existing")
        _, lookup = self.request("lookup")
        self.assertIn("run", history(lookup))

    def test_study_preserves_partial_usage_and_separate_judgments(self):
        def judge(*args):
            return "pass", "private rationale", {"output_tokens": 2}

        plan, prepared = self.two_judgments(judge)
        answer = dict(success(), usage={"input_tokens": 11, "cached_input_tokens": 4})
        with patch("benchmark._launch", return_value=answer):
            records = fresh(plan, prepared)
        text = (self.root / "studies/run.json").read_text()
        for private in ("Same answer", "private rationale", "session", str(self.root)):
            self.assertNotIn(private, text)
        study = json.loads(text)
        self.assertIn("incomplete token usage", study["limitations"])
        row, = study["jobs"]
        self.assertEqual(row["tokens"], [4, 7, None])
        self.assertEqual([charge["tokens"] for charge in row["judgments"]], [[None, None, 2]] * 2)
        self.assertEqual(json.loads((plan.run_dir / row["evidence"]).read_bytes()),
                         next(iter(records.values())))

    def test_interrupted_failure_vetoes_passes(self):
        members = {case: ("overall", case) for case in ("a", "b", "c")}
        with patch("benchmark._launch", return_value=success()):
            good, prepared = self.request("good", cases=members)
            records = fresh(good, prepared)
            self.assertTrue(baseline_passes(prepared, records, "routine", members))
            plan, broken = self.request("bad", cases=members,
                                        manual=lambda *args, **kw: ("fail", "Unchanged"))
            with self.assertRaises(Interrupted):
                fresh(plan, broken, budget=Budget(1, 120))
        self.assertFalse(baseline_passes(prepared, records, "routine", members))
        _, lookup = self.request("lookup", cases=members)
        with self.assertRaisesRegex(ValueError, "conflicting"):
            history(lookup)

    def two_judgments(self, judge, *, extra_effort=None, repetitions=1, name="run"):
        rule = {"kind": "manual", "evaluator": "agent", "rubric": "Check the change",
                "model": "judge", "effort": "low"}
        criteria = {"a": "Content", "b": "Style"}
        grading = {"kind": "hybrid", "components": {key: [rule] for key in criteria}}
        if extra_effort:
            criteria["c"] = "Accuracy"
            grading["components"]["c"] = [dict(rule, effort=extra_effort)]
        root = self.root / name
        case = b.freeze(root, "one", "Edit", criteria, self.fixture, grading)
        plan = b.Plan(root, {"one": case}, {"baseline": ()}, (("mock", "low"),),
                      repetitions={"one": repetitions}, judge=judge)
        return plan, b.prepare(plan)

    def test_interrupted_judgment_keeps_verified_failure(self):
        def judge(identity, key, *args):
            if key == "b":
                raise KeyboardInterrupt
            return "fail", "verified failure", None

        def passed(*args):
            return "pass", "checked", None

        with patch("benchmark._launch", return_value=success()):
            plan, prepared = self.two_judgments(judge)
            with self.assertRaises(KeyboardInterrupt):
                fresh(plan, prepared)
            fresh(*self.two_judgments(passed, name="good"))
        summary = json.loads((plan.run_dir / "interrupted.json").read_bytes())
        self.assertEqual(summary["jobs"][0]["verdicts"], {"a": "fail", "b": "unverified"})
        _, lookup = self.two_judgments(passed, name="lookup")
        with self.assertRaisesRegex(ValueError, "conflicting"):
            history(lookup)

    def test_unsupported_judge_skips_only_that_judge(self):
        def judge(identity, key, part, *args):
            self.calls.append(key)
            if part["effort"] == "low":
                raise failed("model_not_found")
            return "pass", "Checked", None

        plan, prepared = self.two_judgments(judge, extra_effort="medium", repetitions=2)
        with patch("benchmark._launch", return_value=success()), self.assertRaises(Interrupted):
            fresh(plan, prepared, workers=1)
        self.assertEqual(self.calls, ["a", "c", "c"])
        summary = json.loads((plan.run_dir / "interrupted.json").read_bytes())
        self.assertEqual(summary["blocked"], [["judge", "low"]])
        self.assertEqual(summary["jobs"][0]["diagnostic"],
                         {"category": "unsupported", "model": "judge", "effort": "low", "criterion": "a"})
        self.assertEqual(summary["charged_or_reserved"], 5)
        for job in summary["jobs"]:
            self.assertEqual(job["status"], "completed")
            self.assertEqual(job["verdicts"], {"a": "unverified", "b": "unverified", "c": "pass"})

    def test_repeated_judge_failure_interrupts_within_attempt(self):
        def judge(identity, key, *args):
            self.calls.append(key)
            raise failed("opaque private-value")

        plan, prepared = self.two_judgments(judge, extra_effort="low")
        with patch("benchmark._launch", return_value=success()), self.assertRaisesRegex(Interrupted, "repeated"):
            fresh(plan, prepared)
        self.assertEqual(self.calls, ["a", "b"])
        self.assertFalse((plan.run_dir / "complete.json").exists())
        attempt = next((plan.run_dir / "attempts").iterdir()).read_text()
        self.assertNotIn("private-value", attempt)
        for charge in json.loads(attempt)["judgments"]:
            self.assertEqual((charge["model"], charge["effort"]), ("judge", "low"))
            self.assertEqual(charge["diagnostic"]["category"], "ambiguous")

    def test_successful_judgment_resets_failure_streak(self):
        def judge(identity, key, *args):
            if key != "b":
                raise failed("opaque")
            return "fail", "Missing style", None

        with patch("benchmark._launch", return_value=success()):
            records = fresh(*self.two_judgments(judge, extra_effort="low"))
        record, = records.values()
        self.assertEqual(record["verdicts"], {"a": "unverified", "b": "fail", "c": "unverified"})

    def test_case_timeouts_in_judging_do_not_stop_the_run(self):
        def judge(*args):
            raise subprocess.TimeoutExpired("judge", 1)

        with patch("benchmark._launch", return_value=success()):
            records = fresh(*self.two_judgments(judge))
        self.assertEqual(launches(records), 3)
        record, = records.values()
        self.assertEqual(record["verdicts"], {"a": "unverified", "b": "unverified"})

    def test_judge_failure_streak_survives_successful_tasks(self):
        def judge(*args):
            self.calls.append("judge")
            raise failed("opaque")

        plan, prepared = self.request(evaluator="agent", judge=judge, repetitions={"one": 3})
        with patch("benchmark._launch", return_value=success()), self.assertRaisesRegex(Interrupted, "repeated"):
            fresh(plan, prepared, workers=1)
        self.assertEqual(len(self.calls), 2)

    def test_first_judge_auth_failure_stops_next_judgment(self):
        def judge(identity, key, *args):
            self.calls.append(key)
            raise failed("401 Bearer private-value")

        plan, prepared = self.two_judgments(judge)
        self.assertEqual(planned_launches(prepared).total(), 3)
        with patch("benchmark._launch", return_value=success()), self.assertRaises(Interrupted):
            fresh(plan, prepared, budget=Budget(3, 60))
        self.assertEqual(self.calls, ["a"])
        summary = json.loads((plan.run_dir / "interrupted.json").read_bytes())
        self.assertEqual(summary["charged_or_reserved"], 2)
        self.assertEqual(summary["jobs"][0]["diagnostic"]["category"], "infrastructure")
        attempt = next((plan.run_dir / "attempts").iterdir()).read_text()
        self.assertNotIn("private-value", attempt)
        self.assertEqual(json.loads(attempt)["verdicts"], {"a": "unverified", "b": "unverified"})

    def test_judge_rate_limit_pauses_before_next_criterion_once(self):
        def judge(identity, key, *args):
            self.calls.append(key)
            if key == "a":
                raise failed("429 Retry-After: 7")
            return "pass", "Checked style", None

        with patch("benchmark._launch", return_value=success()), patch(
            "benchmark_batches.time.sleep", side_effect=self.calls.append
        ):
            records = fresh(*self.two_judgments(judge), budget=Budget(3, 60))
        self.assertEqual(self.calls, ["a", 7, "b"])
        record, = records.values()
        self.assertEqual(record["judgments"][0]["diagnostic"]["category"], "rate")
        self.assertEqual(record["verdicts"], {"a": "unverified", "b": "pass"})
        self.assertEqual(launches(records), 3)

    def test_judge_cooldown_exceeding_budget_stops_without_another_charge(self):
        def judge(identity, key, *args):
            self.calls.append(key)
            raise failed("429 Retry-After: 80")

        plan, prepared = self.two_judgments(judge)
        with patch("benchmark._launch", return_value=success()), patch(
            "benchmark_batches.time.sleep", side_effect=self.calls.append
        ), self.assertRaisesRegex(Interrupted, "cooldown"):
            fresh(plan, prepared, budget=Budget(3, 60))
        self.assertEqual(self.calls, ["a"])
        summary = json.loads((plan.run_dir / "interrupted.json").read_bytes())
        self.assertEqual(summary["charged_or_reserved"], 2)
        self.assertEqual(summary["jobs"][0]["diagnostic"]["cooldown"], 80)

    def test_judgment_charges_the_same_budget(self):
        def judge(identity, key, part, work, answer, timeout):
            return "pass", identity[1], None

        with patch("benchmark._launch", return_value=success()):
            records = fresh(*self.request(evaluator="agent", judge=judge), budget=Budget(2, 60))
            self.assertEqual(launches(records), 2)
            with self.assertRaises(Interrupted):
                fresh(*self.request("second", evaluator="agent", judge=judge), budget=Budget(1, 60))

    def test_parallel_jobs_use_distinct_workspaces_and_plan_order(self):
        plan, prepared = self.request(repetitions={"one": 3},
            manual=lambda key, rule, work, answer, **kw: ("pass", (work / "draft").read_text()))
        barrier = threading.Barrier(2)
        workspaces = []

        def launch(prefix, *args):
            work = Path(prefix[prefix.index("/work") - 1])
            workspaces.append(work)
            (work / "draft").write_text(str(work))
            if len(workspaces) > 1:
                barrier.wait(timeout=5)
            return success()

        with patch("benchmark._launch", side_effect=launch):
            records = fresh(plan, prepared, per_model={"mock": 2})
        self.assertEqual(len(set(workspaces)), 3)
        self.assertEqual({r["components"]["overall"]["manual"]["evidence"] for r in records.values()},
                         set(map(str, workspaces)))
        with (plan.run_dir / "results.csv").open() as stream:
            self.assertEqual([row["repetition"] for row in csv.DictReader(stream)], ["1", "2", "3"])

    def git_request(self, *, jobs=20, **options):
        def validate(sources):
            for source in sources:
                self.assertEqual(json.loads((source / "plugin.json").read_bytes())["name"], "adapt-skill")
                self.assertTrue((source / "skills/benchmark-skill/SKILL.md").is_file())
            return dict(skills="pass", resources="pass", package="pass")

        revisions = options.pop("revisions", {"baseline": None, "new": "HEAD"})
        pairs = options.pop("pairs", [("mock", "low")])
        return comparison(revisions, ["replay-plan"], pairs, validate=validate,
                          budget=Budget(jobs, 120), runs=self.root / "runs", **options)

    def test_publication_failure_retains_native_evidence(self):
        for conflict in ("attempts", "unexpected"):
            with self.subTest(conflict=conflict):
                request = self.git_request(manual=lambda *_: ("pass", "Checked"))
                with self.assertRaises(RuntimeError) as failure, request as (plan, prepared):
                    native = plan.run_dir
                    self.addCleanup(shutil.rmtree, native.parent, ignore_errors=True)
                    with patch("benchmark._launch", return_value=success()):
                        records = fresh(plan, prepared)
                    target = self.root / "runs" / native.name
                    (target / conflict).touch()
                self.assertIn(str(native), str(failure.exception))
                self.assertFalse((target / "complete.json").exists())
                self.assertFalse((self.root / "studies").exists())
                self.assertTrue((native / "complete.json").is_file())
                for record in records.values():
                    path = native / "attempts" / (record["attempt_id"] + ".json")
                    self.assertEqual(json.loads(path.read_bytes()), record)

    def test_agent_rule_requires_model_and_effort(self):
        for index, settings in enumerate(({}, {"model": "judge"}, {"effort": "low"},
                                         {"model": " ", "effort": "low"},
                                         {"model": "judge", "effort": 1})):
            rule = dict(kind="manual", evaluator="agent", rubric="Review", **settings)
            with self.subTest(settings=settings), self.assertRaises(ValueError):
                b.freeze(self.root / str(index), "one", "Edit", "Check", self.fixture, rule)

    def test_comparison_freezes_judge_for_reuse(self):
        def judge(identity, key, part, work, answer, timeout):
            self.calls.append((part["model"], part["effort"]))
            return "pass", "Checked", None

        def request(model, effort):
            return self.git_request(evaluator="agent", judge=judge, judge_model=model, judge_effort=effort)

        with self.assertRaises(ValueError), request("reviewer", None):
            self.fail("missing agent effort reached execution")
        with request("reviewer", "low") as (plan, prepared), patch("benchmark._launch", return_value=success()):
            fresh(plan, prepared)
        self.assertEqual(set(self.calls), {("reviewer", "low")})
        with request("reviewer", "low") as (_, lookup):
            self.assertIn(plan.run_dir.name, history(lookup))
        for pair in (("other", "low"), ("reviewer", "medium")):
            with request(*pair) as (_, lookup):
                self.assertFalse(history(lookup))

    def test_git_comparison_publishes_one_reusable_original(self):
        def request():
            return self.git_request(jobs=8, revisions={"old": "HEAD^", "new": "HEAD"},
                                    pairs=[("a", "low"), ("b", "low")],
                                    repetitions={"replay-plan": 2},
                                    manual=lambda *args, identity: ("pass", identity[1]))

        with request() as (plan, prepared), patch("benchmark._launch", return_value=success()):
            records = fresh(plan, prepared)
        self.assertEqual(len(records), 8)
        self.assertFalse(plan.run_dir.exists())
        run_id = plan.run_dir.name
        path = self.root / "studies" / (run_id + ".json")
        study = json.loads(path.read_bytes())
        self.assertEqual(study["run"], run_id)
        self.assertEqual(study["commits"]["new"], subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=Path(__file__).parent, text=True).strip())
        self.assertEqual(len(study["jobs"]), 8)
        path.unlink()
        with request() as (_, lookup):
            offers = history(lookup)
            self.assertEqual(history(lookup, approved=(run_id, offers[run_id])), records)
        self.assertEqual([p.name for p in (self.root / "runs").iterdir()], [run_id])
        self.assertFalse(path.exists())
        path.write_text(json.dumps(study))
        shutil.rmtree(self.root / "runs" / run_id)
        with request() as (_, lookup):
            self.assertFalse(history(lookup))
