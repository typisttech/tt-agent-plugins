"""Compare plugin-eval skill budgets against local Git merge bases."""

import argparse
import json
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

SKILLS = ":(glob)plugins/*/skills/**"
COSTS = ("trigger", "invoke", "deferred")
EXCEPTIONS = {
    # plugins/adapt-skill/references/static-validation.md
    ("adapt-skill", "benchmark-skill", "deferred_cost_tokens-budget-high"):
        "Python source can run without loading it into model context.",
    # plugins/go/README.md#reference-budget-exception
    ("go", "go", "deferred_cost_tokens-budget-high"):
        "The analyzer counts all references. The skill selects guides by task.",
}


def analyzer():
    if cli := shutil.which("plugin-eval"):
        return [cli]
    home = Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex")
    sources = [p for p in home.glob("plugins/cache/*/plugin-eval/*/scripts/plugin-eval.js") if p.is_file()]
    if len(sources) != 1:
        raise ValueError(f"plugin-eval absent from PATH, found {len(sources)} installed CLI sources")
    if not shutil.which("node"):
        raise ValueError("node required for installed plugin-eval")
    return ["node", sources[0]]


def run(command, **kwargs):
    result = subprocess.run(command, capture_output=True, **kwargs)
    if result.returncode:
        reason = (result.stderr or result.stdout).decode(errors="replace").strip()
        raise ValueError(f"{command[0]} exited {result.returncode}: {reason}")
    return result.stdout


def snapshot(git, folder):
    files = git("ls-files", "-z", "--", SKILLS)
    git("checkout-index", f"--prefix={folder}/", "-z", "--stdin", input=files)


def changes(git, base, old, current):
    diff = git("diff", "--cached", "-M", "--name-status", "-z", base, "--", SKILLS)
    fields = iter(os.fsdecode(diff).split("\0")[:-1])
    roots = set()
    renamed = {}
    for status in fields:
        source = Path(next(fields))
        target = Path(next(fields)) if status.startswith("R") else source
        roots.update(Path(*p.parts[:4]) for p in (source, target))
        if source.name == target.name == "SKILL.md" and source != target:
            renamed[source.parent] = target.parent

    before = {p for p in roots if (old / p / "SKILL.md").is_file()}
    after = {p for p in roots if (current / p / "SKILL.md").is_file()}
    for path in sorted(before):
        if path in after:
            yield "modified", path, path
        elif renamed.get(path) in after - before:
            yield "renamed", path, renamed[path]
            after.remove(renamed[path])
        else:
            yield "removed", path, None
    for path in sorted(after - before):
        yield "added", None, path


def analyze(cli, path):
    report = json.loads(run([*cli, "analyze", path, "--format", "json"]))
    if report["target"]["kind"] != "skill":
        raise ValueError("plugin-eval did not recognize a skill")
    costs = [report["budgets"][f"{name}_cost_tokens"] for name in COSTS]
    if not isinstance(report["checks"], list):
        raise ValueError("missing plugin-eval checks")
    findings = {c["id"]: c["status"] for c in report["checks"] if c["category"] == "budget"}
    for name, cost in zip(COSTS, costs):
        value, limit = cost["value"], cost["thresholds"]["heavyMax"]
        expected = {"good": None, "moderate": None, "heavy": "warn", "excessive": "fail"}[cost["band"]]
        if (type(value) is not int or value < 0 or type(limit) is not int
                or (value > limit) != (expected == "fail")
                or findings.get(f"{name}_cost_tokens-budget-high") != expected):
            raise ValueError(f"inconsistent {name} budget")
    return costs, findings


def label(path):
    return f"{path.parts[1]}:{path.name}"


def report_change(kind, name, target, before, after, findings, verbose):
    details = []
    failed = False
    for finding, status in findings.items():
        reason = EXCEPTIONS.get((target.parts[1], target.name, finding))
        if reason:
            details.append(f"excepted {status} {finding}: {reason}")
        elif status == "fail":
            failed = True
            details.append(f"FAIL {finding}")
        elif verbose:
            details.append(f"{status} {finding}")
    estimates = []
    for i, cost in enumerate(after or before):
        value = cost["value"]
        delta = f" ({value - before[i]['value']:+})" if before and after else ""
        limit = f"/{cost['thresholds']['heavyMax']}" if verbose or failed else ""
        warning = " warn" if after and not verbose and cost["band"] == "heavy" else ""
        estimates.append(f"{COSTS[i]} {value}{limit}{delta}{warning}")
    print(f"{kind} {name}: " + ", ".join(estimates))
    for detail in details:
        print(f"  {detail}")
    return failed


def compare(cli, git, ref, root, verbose):
    base = git("merge-base", "--", "HEAD", ref).decode().strip()
    print(f"Base {ref} ({base[:10]}) · estimated tokens")
    old, current = root / base, root / "current"
    git("read-tree", base)
    snapshot(git, old)
    files = run(["git", "ls-files", "--cached", "--others", "--exclude-standard", "-z", "--", SKILLS])
    git("read-tree", "--empty")
    git("update-index", "--add", "--remove", "-z", "--stdin", input=files)
    snapshot(git, current)
    result = 0
    count = 0
    for kind, source, target in changes(git, base, old, current):
        count += 1
        name = label(target or source)
        if kind == "renamed":
            name = f"{label(source)} -> {name}"
        before = []
        if source:
            try:
                before, _ = analyze(cli, old / source)
            except (OSError, ValueError, KeyError, TypeError) as error:
                print(f"BLOCKED base {name}: {error}")
                result = 2
                if not target:
                    continue
        try:
            after, findings = analyze(cli, current / target) if target else ([], {})
        except (OSError, ValueError, KeyError, TypeError) as error:
            print(f"BLOCKED {kind} {name}: {error}")
            result = 2
            continue

        failed = report_change(kind, name, target, before, after, findings, verbose)
        result = max(result, int(failed))
    if not count:
        print("No changed skills")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", default=os.getenv("CHECK_BASE", "main"))
    parser.add_argument("--original-base", default=os.getenv("ORIGINAL_BASE"))
    parser.add_argument("--verbose", action="store_true")
    args = parser.parse_args()
    try:
        cli = analyzer()
        os.chdir(os.fsdecode(run(["git", "rev-parse", "--show-toplevel"]).rstrip(b"\n")))
    except (OSError, ValueError) as error:
        print(f"BLOCKED: {error}")
        return 2
    result = 0
    for ref in dict.fromkeys([args.base, args.original_base]):
        if ref is None:
            continue
        with tempfile.TemporaryDirectory() as folder:
            # Include untracked resources and let Git detect moves without touching the user's index.
            env = dict(os.environ, GIT_INDEX_FILE=f"{folder}/index")

            def git(*args, **kwargs):
                return run(["git", *args], env=env, **kwargs)

            try:
                result = max(result, compare(cli, git, ref, Path(folder), args.verbose))
            except (OSError, ValueError) as error:
                print(f"BLOCKED {ref}: {error}")
                result = 2
    return result


if __name__ == "__main__":
    raise SystemExit(main())
