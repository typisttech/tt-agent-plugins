"""Select whole case groups before freezing a benchmark plan."""

import json
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

from benchmark import _case_files
from benchmark_grading import grading_rules


@dataclass(frozen=True)
class Budget:
    jobs: int
    seconds: int

    def __post_init__(self):
        if any(type(n) is not int or n < 0 for n in (self.jobs, self.seconds)):
            raise ValueError("use nonnegative whole jobs and seconds")


def launches(attempts):
    """Count execution starts in the mapping returned by fresh(), never history()."""
    return sum((record.get("phase") != "setup") + len(record.get("judgments", ()))
               for record in attempts.values())


def planned_launches(draft, *, judgments=None):
    """Count task and agent launches by case, assuming no skips."""
    counts = Counter(job.case for job in draft.jobs)
    declared = {} if judgments is None else judgments
    if not isinstance(declared, dict) or declared.keys() - counts.keys() or any(
        type(n) is not int or n < 0 for n in declared.values()
    ):
        raise ValueError("declare nonnegative whole judgment counts for planned cases")
    rules = getattr(draft, "rules", {})
    for key in counts:
        if key not in rules:
            case = draft.cases[key]
            if case and "grader_sha256" in case:
                _, checks = _case_files(Path(draft.run_dir), key, case)
                grading = json.loads((checks / "grading.json").read_bytes())
                rules[key] = grading_rules(case["criteria"], grading, checks)
        frozen = sum(part["kind"] == "manual" and part["evaluator"] == "agent"
                     for parts in rules.get(key, {}).values() for part in parts)
        counts[key] *= 1 + max(declared.get(key, 0), frozen)
    return counts


def select_cases(draft, groups, *, remaining, final, investigation, judgments=None):
    """Take disjoint (case IDs, estimated seconds) groups in priority order."""
    jobs = remaining.jobs - final.jobs - investigation.jobs
    seconds = remaining.seconds - final.seconds - investigation.seconds
    if jobs < 0 or seconds < 0:
        raise ValueError("reserves exceed remaining budget")

    counts = planned_launches(draft, judgments=judgments)
    selected = []
    for cases, estimate in groups:
        if not isinstance(cases, (tuple, list)) or not cases:
            raise ValueError("each group needs a list or tuple of cases")
        if type(estimate) is not int or estimate <= 0:
            raise ValueError("estimate positive whole seconds per group")
        cost = 0
        for case in cases:
            if case not in counts:
                raise ValueError(f"unknown or repeated case: {case}")
            cost += counts.pop(case)
        if cost <= jobs and estimate <= seconds:
            selected.extend(cases)
            jobs -= cost
            seconds -= estimate
    if counts:
        raise ValueError("group every draft case")
    return tuple(selected)
