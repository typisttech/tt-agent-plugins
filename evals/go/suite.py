"""Freeze selected Go tasks with the existing benchmark runner."""

import json
import shutil
from pathlib import Path
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
TASKS = json.loads((HERE / "tasks.json").read_bytes())
CHECKS = {
    "local-names": dict(a="srv", b="src", c="dst", e="test"),
    "explicit-names": dict(a="source", b="destination", d="test"),
    "handler-names": dict(a="incoming", b="outgoing", e="test"),
    "names-write": dict(a="TestRecordSet_parseCSV_scenario", d="test"),
    "names-audit": dict(a="TestNewAudit", b="TestCountRules", c="TestAdvisory_ruleID",
                        d="TestAdvisory_ruleID_scenario", g="test"),
    "major-upgrade": dict(a="version", b="minimum", build="build", d="test"),
    "names-review": dict(c="unchanged"),
    "preview-only": dict(c="unchanged"),
    "exact-upgrade": dict(c="unchanged"),
}


def fixture(case):
    if case == "exact-upgrade":
        return TASKS["major-upgrade"]["fixture"]
    spec = TASKS[case]["fixture"]
    if case == "explicit-names":
        return {"files": {**fixture("local-names")["files"], **spec["files"]}}
    return spec


def freeze_case(benchmark, run, case):
    task = TASKS[case]
    with TemporaryDirectory() as tmp:
        source = Path(tmp) / "fixture.json"
        spec = fixture(case)
        source.write_text(json.dumps(spec))
        checks = Path(tmp) / "checks"
        checks.mkdir()
        shutil.copy(HERE / "verify.py", checks)
        rules = {}
        for key, criterion in task["criteria"].items():
            rule = CHECKS[case].get(key)
            if not rule:
                rules[key] = [dict(kind="manual", evaluator="human", rubric=criterion)]
                continue
            if rule == "unchanged":
                for name, text in (spec["files"] | spec.get("working_tree_changes", {})).items():
                    path = checks / "before" / name
                    path.parent.mkdir(parents=True, exist_ok=True)
                    path.write_text(text)
                    path.chmod(0o644)
            elif rule not in ("version", "minimum", "build", "test"):
                shutil.copy(HERE / "names.go", checks)
            script = checks / rule
            script.write_text(f'#!/bin/sh\n[ "$1" = "{case}" ] || exit 2\n'
                              f'exec python3 -I "$(dirname "$0")/verify.py" "$1" {rule}\n')
            script.chmod(0o755)
            rules[key] = [dict(kind="executable", script=rule)]
        return benchmark.freeze(run, case, task["prompt"], task["criteria"], source,
                                dict(kind="hybrid", components=rules), checks)
