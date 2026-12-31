"""Frozen grading plans and criterion-level scheduling."""

import os
from pathlib import Path


def grading_rules(criteria, grading, checks):
    """A legacy single grader covers one joint criterion."""
    if grading["kind"] == "hybrid":
        rules = grading["components"]
        if not isinstance(criteria, dict) or not rules or rules.keys() != criteria.keys():
            raise ValueError("provide components for every criterion")
    else:
        rules = {"overall": [grading]}
    for key, parts in rules.items():
        if not parts or not key:
            raise ValueError("empty criterion")
        seen = set()
        for part in parts:
            kind = part["kind"]
            if kind in seen or kind not in {"manual", "executable", "trace"}:
                raise ValueError("unknown or duplicate grading component")
            seen.add(kind)
            _validate_component(part, checks)
    return rules


def _validate_component(part, checks):
    kind = part["kind"]
    if kind == "manual" and not (part.get("evaluator") and part.get("rubric")):
        raise ValueError("missing evaluator or rubric")
    if kind == "executable":
        script = part.get("script", "verify")
        if (
            Path(script).name != script
            or not (checks / script).is_file()
            or not os.access(checks / script, os.X_OK)
        ):
            raise ValueError("missing executable grader")
    if kind == "trace":
        _validate_trace(part)


def _validate_trace(part):
    if "skill" in part or "expect" in part:
        if not part.get("skill") or part.get("expect") != "loaded":
            raise ValueError("activation rules require a skill and expect=loaded")
    elif not (part.get("order") or part.get("forbid")):
        raise ValueError("missing trace expectation")


def trace_grade(part, attempt):
    _validate_trace(part)
    if "skill" in part:
        state = attempt["activation"].get(part["skill"])
        if state == "unused":
            return "fail"
        if state != "loaded":
            return "unverified"
        if not (part.get("order") or part.get("forbid")):
            return "pass"
    if not attempt["trace_complete"]:
        return "unverified"
    actions = attempt["actions"]
    if set(actions).intersection(part.get("forbid", [])):
        return "fail"
    steps = iter(actions)
    return "pass" if all(action in steps for action in part.get("order", [])) else "fail"


def combine(parts):
    if not parts or any(x not in ("pass", "fail") for x in parts):
        return "unverified"
    return "fail" if "fail" in parts else "pass"


def _comparison_matrix(ready, pairs):
    if not pairs or len(set(pairs)) != len(pairs):
        raise ValueError("specify unique ordered pairs")
    matrix = {pair: {} for pair in pairs}
    for prepared in ready:
        job, _, _ = prepared
        if type(job.repetition) is not int or job.repetition < 1:
            raise ValueError("invalid repetition")
        key = (job.case, job.variant, job.repetition)
        group = matrix[(job.model, job.effort)]
        if key in group:
            raise ValueError("duplicate job")
        group[key] = prepared
    keys = matrix[pairs[0]].keys()
    if not keys or any(group.keys() != keys for group in matrix.values()):
        raise ValueError("incomplete comparison matrix")

    return matrix


def _validate_plan(keys, impact_cases, pruning_cases, repetitions):
    """All configurations have the same keys. Check the variants within one."""
    variants = {}
    for case, variant, number in keys:
        variants.setdefault(case, {}).setdefault(variant, set()).add(number)
    if impact_cases & pruning_cases:
        raise ValueError("pruning and skill impact cases must be disjoint")
    if any("baseline" not in variants.get(case, {}) for case in pruning_cases):
        raise ValueError("pruning requires a planned baseline")
    for case in impact_cases:
        group = variants.get(case, {})
        if "baseline" not in group or len(group) < 2:
            raise ValueError("skill impact requires baseline and skill")
    if repetitions.keys() - variants.keys():
        raise ValueError("missing case in repetition plan")
    for case, group in variants.items():
        first = next(iter(group.values()))
        count = repetitions.get(case, len(first))
        if type(count) is not int or count < 1:
            raise ValueError(f"invalid repetition count for {case}")
        # Positive, distinct numbers with count == maximum cover exactly 1..count.
        if any(len(numbers) != count or max(numbers) != count for numbers in group.values()):
            raise ValueError(f"unmatched repetitions for {case}")


def _active_criteria(case, rules, pruning, baseline, prior_failures, remaining):
    if not pruning:
        return list(rules)
    elif baseline:
        return [k for k in rules if (case, k) not in prior_failures]
    else:
        return [k for k in rules if (case, k) in remaining]


def schedule(ready, pairs, evaluate, *, impact_cases=(), pruning_cases=(), repetitions=None):
    """Resolve every baseline before running eligible variants in confirmed order."""
    impact_cases = frozenset(impact_cases)
    pruning_cases = frozenset(pruning_cases)
    pairs = tuple(pairs)
    matrix = _comparison_matrix(ready, pairs)
    keys = matrix[pairs[0]].keys()
    _validate_plan(keys, impact_cases, pruning_cases, repetitions or {})

    failed = set()
    remaining = set()
    for baseline in (True, False):
        for group in matrix.values():
            prior_failures = failed.copy()
            for (case, variant, _), prepared in group.items():
                if (variant == "baseline") != baseline:
                    continue
                rules = prepared[1]["rules"]
                active = _active_criteria(
                    case,
                    rules,
                    case in pruning_cases,
                    baseline,
                    prior_failures,
                    remaining,
                )
                verdicts = evaluate(prepared, active) if active else {}
                row = {}
                for k in rules:
                    value = verdicts.get(k, "unverified") if k in active else "skipped"
                    if k in active and value not in ("pass", "fail", "unverified"):
                        raise ValueError("unknown criterion verdict")
                    row[k] = value
                    if baseline and case in pruning_cases and value == "fail":
                        failed.add((case, k))
                    if baseline and case in pruning_cases and value != "pass":
                        remaining.add((case, k))
                yield prepared[0], row
