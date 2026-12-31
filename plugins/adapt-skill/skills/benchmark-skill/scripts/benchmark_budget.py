"""Select whole case groups before freezing a benchmark plan."""

from collections import Counter
from dataclasses import dataclass


@dataclass(frozen=True)
class Budget:
    jobs: int
    seconds: int

    def __post_init__(self):
        if any(type(n) is not int or n < 0 for n in (self.jobs, self.seconds)):
            raise ValueError("use nonnegative whole jobs and seconds")


def launches(attempts):
    """Count execution starts in the mapping returned by fresh(), never history()."""
    return sum(record.get("phase") != "setup" for record in attempts.values())


def select_cases(draft, groups, *, remaining, final, investigation):
    """Take disjoint (case IDs, estimated seconds) groups in priority order."""
    jobs = remaining.jobs - final.jobs - investigation.jobs
    seconds = remaining.seconds - final.seconds - investigation.seconds
    if jobs < 0 or seconds < 0:
        raise ValueError("reserves exceed remaining budget")

    counts = Counter(job.case for job in draft.jobs)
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
