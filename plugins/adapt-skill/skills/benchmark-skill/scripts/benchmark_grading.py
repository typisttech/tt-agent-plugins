"""Frozen grading rules and component verdicts."""

import os
from pathlib import Path


def grading_rules(criteria, grading, checks):
    """A single grader covers one joint criterion."""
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
            if kind in seen or kind not in {"manual", "executable"}:
                raise ValueError("unknown or duplicate grading component")
            seen.add(kind)
            _validate_component(part, checks)
    return rules


def _validate_component(part, checks):
    kind = part["kind"]
    if kind == "manual" and not (part.get("evaluator") and part.get("rubric")):
        raise ValueError("missing evaluator or rubric")
    if kind == "manual" and part["evaluator"] == "agent":
        for key in ("model", "effort"):
            if not isinstance(part.get(key), str) or not part[key].strip():
                raise ValueError(f"missing agent judge {key}")
    if kind == "executable":
        script = part.get("script", "verify")
        if (
            Path(script).name != script
            or not (checks / script).is_file()
            or not os.access(checks / script, os.X_OK)
        ):
            raise ValueError("missing executable grader")


def combine(parts):
    if not parts or any(x not in ("pass", "fail") for x in parts):
        return "unverified"
    return "fail" if "fail" in parts else "pass"
