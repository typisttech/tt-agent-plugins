"""Run inside the benchmark grader sandbox, with the submitted workspace as cwd."""

import json
import os
import subprocess
import sys
from pathlib import Path

checks = Path(__file__).parent


def check(rule):
    if rule == "unchanged":
        before = checks / "before"
        result = subprocess.run(["diff", "-qr", "--no-dereference", "-x", ".git", before, "."],
                                stdout=subprocess.DEVNULL)
        if result.returncode not in (0, 1):
            result.check_returncode()
        return result.returncode == 0 and all(
            path.stat().st_mode == path.relative_to(before).stat().st_mode
            for path in before.rglob("*") if path.is_file()
        )
    if rule in ("build", "test"):
        args = ["build"] if rule == "build" else ["test", "-count=1", "-timeout=12s"]
        result = subprocess.run(["go", *args, "./..."], stdout=subprocess.DEVNULL)
        return result.returncode == 0
    if rule in ("version", "minimum"):
        result = subprocess.run(["go", "mod", "edit", "-json"], capture_output=True)
        if result.returncode:
            return False
        module = json.loads(result.stdout)
        if rule == "minimum":
            return module.get("Go") in ("1.26", "1.26.0")
        return any(dep["Path"] == "example.com/greet/v2" and dep["Version"] == "v2.0.1"
                   and not dep.get("Indirect") for dep in module.get("Require") or [])

    if rule.startswith("Test"):
        package = subprocess.run(["go", "list", "-json", "."], capture_output=True)
        if package.returncode:
            return False
        selected = json.loads(package.stdout)
        files = selected.get("TestGoFiles", []) + selected.get("XTestGoFiles", [])
    elif rule in ("incoming", "outgoing"):
        files = ["proxy.go"]
    else:
        files = ["transfer.go"]
    result = subprocess.check_output(["go", "run", checks / "names.go", rule, *files])
    return {b"true\n": True, b"false\n": False}[result]


if __name__ == "__main__":
    case, rule = sys.argv[1:]
    os.environ.update(GOPROXY="off", GOTOOLCHAIN="local", GOWORK="off", GOFLAGS="")
    print(json.dumps({"case": case, "outcome": "pass" if check(rule) else "fail"}))
