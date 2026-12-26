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
                if "skill" in part:
                    if not part["skill"] or part.get("expect") not in ("loaded", "unused"):
                        raise ValueError("invalid activation rule")
                elif not (part.get("order") or part.get("forbid")):
                    raise ValueError("missing trace expectation")
    return rules


def trace_grade(part, attempt):
    if "skill" in part:
        state = attempt["activation"].get(part["skill"])
        if state not in ("loaded", "unused"):
            return "unverified"
        if state != part["expect"]:
            return "fail"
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


def schedule(ready, pairs, evaluate):
    """Resolve every baseline before running eligible variants in confirmed order."""
    if not pairs or len(set(pairs)) != len(pairs):
        raise ValueError("specify unique ordered pairs")
    matrix = {pair: {} for pair in pairs}
    for prepared in ready:
        job, _, _ = prepared
        key = (job.case, job.variant)
        group = matrix[(job.model, job.effort)]
        if key in group:
            raise ValueError("duplicate job")
        group[key] = prepared
    keys = matrix[pairs[0]].keys()
    if not keys or any(group.keys() != keys for group in matrix.values()):
        raise ValueError("incomplete comparison matrix")

    failed = set()
    passes = {}
    for baseline in (True, False):
        for group in matrix.values():
            for (case, variant), prepared in group.items():
                if (variant == "baseline") != baseline:
                    continue
                rules = prepared[1]["rules"]
                if baseline:
                    active = [k for k in rules if (case, k) not in failed]
                else:
                    active = [k for k in rules if passes.get((case, k), 0) < len(pairs)]
                verdicts = evaluate(prepared, active) if active else {}
                row = {}
                for k in rules:
                    value = verdicts.get(k, "unverified") if k in active else "skipped"
                    if k in active and value not in ("pass", "fail", "unverified"):
                        raise ValueError("unknown criterion verdict")
                    row[k] = value
                    if baseline and value == "fail":
                        failed.add((case, k))
                    if baseline and value == "pass":
                        passes[case, k] = passes.get((case, k), 0) + 1
                yield prepared[0], row
