"""Plan matched benchmark jobs and select criteria for pruning."""

import re
from dataclasses import dataclass, replace
from itertools import groupby
from pathlib import Path


@dataclass(frozen=True)
class Job:
    case: str
    model: str
    effort: str
    variant: str = "baseline"
    repetition: int = 1
    active: tuple[str, ...] | None = None


def jobs(plan) -> tuple[Job, ...]:
    """Validate and expand in configuration, case, variant, repetition order."""
    pairs = tuple(plan.pairs)
    if not pairs or not plan.cases or not plan.variants:
        raise ValueError("specify configurations, cases and variants")
    for pair in pairs:
        if (
            not isinstance(pair, (tuple, list))
            or len(pair) != 2
            or not all(isinstance(value, str) and value for value in pair)
        ):
            raise ValueError("specify (model, effort) pairs")
    if len({tuple(pair) for pair in pairs}) != len(pairs):
        raise ValueError("duplicate model and effort pair")

    for kind, labels in (("case", plan.cases), ("variant", plan.variants)):
        for label in labels:
            if not isinstance(label, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]*", label):
                raise ValueError(f"invalid {kind} label {label!r}")
    if plan.repetitions.keys() - plan.cases.keys():
        raise ValueError("repetition count for unknown case")
    for case, count in plan.repetitions.items():
        if type(count) is not int or count < 1:
            raise ValueError(f"invalid repetition count for {case}")

    for variant, sources in plan.variants.items():
        if not isinstance(sources, tuple):
            raise ValueError(f"expected a tuple of source paths for {variant}")
        if (variant == "baseline") != (sources == ()):
            raise ValueError("baseline must be empty and other variants must have pinned sources")
        if not all(isinstance(source, (str, Path)) and str(source) for source in sources):
            raise ValueError(f"invalid source path for {variant}")
        if len({Path(source) for source in sources}) != len(sources):
            raise ValueError(f"duplicate source paths for {variant}")

    return tuple(
        Job(case, model, effort, variant, repetition)
        for model, effort in pairs
        for case in plan.cases
        for variant in plan.variants
        for repetition in range(1, plan.repetitions.get(case, 1) + 1)
    )


MINIMUM = {"routine": 3, "subtle": 5, "high": 10}


def baseline_passes(benchmark, attempts, risk, members):
    """Apply today's scenario mapping to all requested baseline jobs for one cut."""
    if hasattr(benchmark, "_run_dir"):
        from benchmark_archive import intact_original, prior_failures

        if not intact_original(benchmark, attempts):
            return False
        for job, key in prior_failures(benchmark):
            if job.variant == "baseline" and job.case in members and key == members[job.case][0]:
                return False
    cases = set()
    scenarios = set()
    for job in benchmark.jobs:
        if job.variant != "baseline" or job.case not in members:
            continue
        key, scenario = members[job.case]
        result = attempts.get(job)
        if (not isinstance(scenario, str) or not scenario.strip() or not result
                or result["status"] != "completed" or result["verdicts"].get(key) != "pass"):
            return False
        cases.add(job.case)
        scenarios.add(scenario)
    return cases == set(members) and len(scenarios) >= MINIMUM[risk]


def prune(plan, benchmark, *, pruning_cases=(), groups=(), batches=None) -> tuple[tuple[Job, dict], ...]:
    """Use prepared rules and return one verdict row per job, baselines first."""
    schedule = benchmark.jobs
    if plan.jobs != schedule:
        raise ValueError("plan jobs differ from the prepared schedule")

    pruning_cases = frozenset(pruning_cases)
    baseline_cases = {job.case for job in schedule if job.variant == "baseline"}
    if pruning_cases - baseline_cases:
        raise ValueError("pruning requires planned cases with a baseline")

    ordered = sorted(schedule, key=lambda job: job.variant != "baseline")
    rules = benchmark.rules

    # The caller identifies distinct scenarios testing the same criterion.
    # A local criterion name alone has no meaning across cases.
    related = {}
    retained = {(case, key) for case in pruning_cases for key in rules[case]}
    for risk, members in groups:
        if risk not in MINIMUM or not members:
            raise ValueError("invalid pruning risk or empty group")
        group_keys = set()
        scenarios = set()
        for case, entry in members.items():
            if not isinstance(entry, tuple) or len(entry) != 2:
                raise ValueError("expected (criterion, scenario) for each pruning case")
            key, scenario = entry
            if not isinstance(scenario, str) or not scenario.strip():
                raise ValueError("missing pruning scenario")
            if case not in pruning_cases or key not in rules[case] or (case, key) in related:
                raise ValueError("unknown or repeated pruning criterion")
            group_keys.add((case, key))
            scenarios.add(scenario)
        related.update(dict.fromkeys(group_keys, group_keys))
        # Always compare high-risk guidance pending explicit user approval.
        if risk != "high" and len(scenarios) >= MINIMUM[risk]:
            retained.difference_update(group_keys)

    for case in pruning_cases:
        for key in rules[case]:
            related.setdefault((case, key), {(case, key)})

    if pruning_cases and batches:
        from benchmark_archive import prior_failures

        for job, key in prior_failures(benchmark):
            if job.variant == "baseline":
                retained.update(related.get((job.case, key), ()))

    rows = []
    failed = set()
    for (baseline, _, _), group in groupby(
        ordered, key=lambda job: (job.variant == "baseline", job.model, job.effort)
    ):
        failures = set()
        selected = {}
        for job in group:
            keys = tuple(rules[job.case])
            active = keys
            if job.case in pruning_cases:
                if baseline:
                    active = tuple(key for key in keys if (job.case, key) not in failed)
                else:
                    active = tuple(key for key in keys if (job.case, key) in retained)
            selected[job] = replace(job, active=active)
        pending = [job for job in selected.values() if job.active]
        results = (batches.dispatch(benchmark, pending, related) if batches else
                   {job: benchmark.run(job) for job in pending})
        for job, request in selected.items():
            active = request.active
            row = dict.fromkeys(rules[job.case], "skipped")
            if active:
                result = results.get(request, {"status": "invalid"})
                verdicts = result.get("verdicts", {}) if result["status"] == "completed" else {}
                row.update((key, verdicts.get(key, "unverified")) for key in active)
            rows.append((job, row))
            if baseline and job.case in pruning_cases:
                for key in active:
                    member = (job.case, key)
                    peers = related.get(member, (member,))
                    if row[key] == "fail":
                        failures.update(peers)
                    if row[key] != "pass":
                        retained.update(peers)
        failed.update(failures)
    return tuple(rows)
