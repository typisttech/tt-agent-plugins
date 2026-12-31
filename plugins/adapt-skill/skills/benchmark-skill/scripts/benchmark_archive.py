"""Finish one fresh evaluation or read one complete original without inference."""

import csv
import json
from collections import Counter, defaultdict
from datetime import datetime
from itertools import combinations

from benchmark import (
    _case_files, _dependency_digest, _runtime_binaries, _runtime_identity,
    _write_new_json, canonical, digest, utc,
)
from benchmark_batches import Batches
from benchmark_install import check_snapshot
from benchmark_driver import Job, prune
from benchmark_grading import combine
from benchmark_tree import tree


def tokens(usage):
    def count(name):
        value = usage.get(name) if isinstance(usage, dict) else None
        return value if type(value) is int and value >= 0 else None

    total = count("input_tokens")
    cached = count("cached_input_tokens")
    if total is not None and cached is not None and cached > total:
        cached = None
    uncached = total - cached if total is not None and cached is not None else None
    return cached, uncached, count("output_tokens")


def _counts(values):
    return " / ".join("unknown" if x is None else str(x) for x in values)


def _comparisons(entries):
    completed = [entry for entry in entries if entry[1] == "completed"]
    for left, right in combinations(completed, 2):
        first, _, before, base_usage, _ = left
        second, _, after, usage, _ = right
        shared = [
            key for key in before
            if before[key] in ("pass", "fail") and after[key] in ("pass", "fail")
        ]
        changes = [f"{key} {before[key]} to {after[key]}" for key in shared if before[key] != after[key]]
        outcome = ", ".join(changes) or "unchanged verified outcomes"
        if not shared:
            outcome = "no shared verified outcomes"
        if all((before[key] == "skipped") == (after[key] == "skipped") for key in before):
            delta = [a - b if None not in (a, b) else None for a, b in zip(usage, base_usage)]
            cost = f"Token change {_counts(delta)}"
        else:
            cost = "Different evaluation scopes. Individual usage only."
        yield f"- {second} compared with {first}, {outcome}. {cost}"


def _reports(root, start, end, rows, attempts):
    lines = [
        f"# Benchmark run {root.name}", "", f"{start} to {end}", "",
        "[Plan and runtime](environment.json) | [Results](results.csv)", "",
        "Measured tokens per attempt in order of cached input, uncached input, and output.",
        "Compare variants within each case, configuration, and repetition. "
        "Compare shared verified outcomes. Token changes require the same evaluated criteria.", "",
    ]
    jobs = []
    limitations = set()
    groups = defaultdict(Counter)
    samples = defaultdict(Counter)
    matches = defaultdict(list)
    with (root / "results.csv").open("x", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow([
            "run", "case", "model", "effort", "variant", "repetition", "attempt", "session",
            "actual_model", "actual_effort", "start", "end", "status", "verdicts",
            "cached_input", "uncached_input", "output", "evidence",
        ])
        for job, verdicts in rows:
            attempt = attempts.get(job, {})
            status = attempt.get("status", "skipped")
            ident = attempt.get("attempt_id", "")
            link = f"attempts/{ident}.json" if ident else ""
            usage = tokens(attempt.get("usage"))
            item = {
                "case": job.case, "variant": job.variant, "model": job.model,
                "effort": job.effort, "repetition": job.repetition,
                "status": status, "verdicts": verdicts, "tokens": usage,
                "evidence": link or None,
            }
            if attempt.get("judgments"):
                item["judgments"] = [
                    {"criterion": charge["criterion"], "model": charge["model"],
                     "effort": charge["effort"], "tokens": tokens(charge["usage"])}
                    for charge in attempt["judgments"]
                ]
            if attempt and ("actual_model" not in attempt or "actual_effort" not in attempt):
                limitations.add("actual model or effort unreported")
            if attempt and (None in usage or any(None in j["tokens"] for j in item.get("judgments", ()))):
                limitations.add("incomplete token usage")
            jobs.append(item)
            group = job.model, job.effort, job.variant
            groups[group][status] += 1
            for key, value in verdicts.items():
                samples[group, job.case, key][value] += 1
            matches[job.case, job.model, job.effort, job.repetition].append(
                (job.variant, status, verdicts, usage, link)
            )
            writer.writerow([
                root.name, job.case, job.model, job.effort, job.variant, job.repetition, ident,
                *(attempt.get(key, "unknown") for key in
                  ("session", "actual_model", "actual_effort", "start", "end")),
                status, canonical(verdicts).decode(), *("unknown" if x is None else x for x in usage), link,
            ])

    for group, counts in groups.items():
        summary = ", ".join(f"{counts[key]} {key}" for key in ("completed", "invalid", "skipped"))
        lines.extend([f"## {' '.join(group)}", "", summary, ""])
        for (pair, case, key), scores in samples.items():
            if pair != group:
                continue
            passed, failed = scores["pass"], scores["fail"]
            verified = passed + failed
            flag = "mixed" if passed and failed else "fewer than two verified" if verified < 2 else ""
            if flag:
                limitations.add(flag)
            lines.append(f"- {case} / {key} has {passed}/{verified} passes, {failed} failures, "
                         f"{scores['unverified']} unverified, {scores['skipped']} skipped. {flag}".rstrip())
        lines.append("")
    lines += ["## Matched outcomes and usage", ""]
    for (case, model, effort, repetition), entries in matches.items():
        lines += [f"### {case} {model} {effort} repetition {repetition}", ""]
        for variant, status, verdicts, usage, link in entries:
            label = f"[{variant}]({link})" if link else variant
            lines.append(f"- {label} {status} {json.dumps(verdicts)}. Tokens {_counts(usage)}")
            job = Job(case, model, effort, variant, repetition)
            for charge in attempts.get(job, {}).get("judgments", ()):
                lines.append(f"  - Judgment for {charge['criterion']}. Tokens {_counts(tokens(charge['usage']))}")
        lines.extend(_comparisons(entries))
        lines.append("")
    with (root / "report.md").open("x", encoding="utf-8") as report:
        report.write("\n".join(lines))
    return jobs, sorted(limitations)


def _study_path(root):
    parent = root.parent
    project = parent.parent if parent.name == "runs" else parent
    return project / "studies" / (root.name + ".json")


def _write_study(root, study):
    path = _study_path(root)
    path.parent.mkdir(exist_ok=True)
    if path.parent.is_symlink():
        raise ValueError("use a separate studies directory")
    _write_new_json(path, study)


def _files(root):
    files = {}
    for name in ("environment.json", "results.csv", "report.md"):
        path = root / name
        if path.is_symlink() or not path.is_file():
            raise ValueError(name)
        files[name] = digest(path.read_bytes())
    for name in ("fixtures", "checks", "attempts", "installations"):
        files[name] = digest(canonical(tree(root / name)))
    return files


def _record_job(record):
    return Job(record["case"], record["requested_model"], record["requested_effort"],
               record["variant"], record["repetition"])


def _attempts(root, benchmark, fresh=False):
    records = {}
    for path in (root / "attempts").iterdir():
        if path.is_symlink() or not path.is_file():
            raise ValueError(path)
        record = json.loads(path.read_bytes())
        ident = record["attempt_id"]
        if record["run_id"] != root.name or not ident or path.name != f"{ident}.json":
            raise ValueError("attempt identity mismatch")
        if fresh and benchmark._attempts[ident] != digest(canonical(record)):
            raise ValueError("attempt changed")
        job = _record_job(record)
        if type(job.repetition) is not int or job in records or job not in benchmark._jobs:
            raise ValueError("duplicate or unexpected job")
        records[job] = record
    return records


class Interrupted(RuntimeError):
    """The diagnostic summary and attempt files are available for inspection."""


def fresh(plan, benchmark, *, budget=None, workers=4, per_model=None, allowance=5,
          **pruning):
    """Run once after live approval. Write the completion record last."""
    root = benchmark._run_dir
    if benchmark._attempts or any((root / "attempts").iterdir()) or any(
        (root / name).exists() for name in ("started", "complete.json", "results.csv", "report.md")
    ):
        raise ValueError("start a new run")
    batches = benchmark._batches
    if batches is not None and (budget is not None or workers != 4 or per_model or allowance != 5):
        raise ValueError("limits already bound before preparation")
    if batches is None:
        batches = Batches(budget, workers=workers, per_model=per_model, allowance=allowance)
    env = _check_prepared(benchmark)
    with (root / "started").open("x") as stream:
        stream.write(utc())
    try:
        scores = dict(prune(plan, benchmark, batches=batches, **pruning))
        if batches.stop or batches.blocked or batches.blocked_judges:
            raise Interrupted(batches.stop or "unsupported configuration")
        attempts = _attempts(root, benchmark, fresh=True)
        rows = [(job, scores[job]) for job in benchmark.jobs]
        expected = {job for job, values in rows if set(values.values()) != {"skipped"}}
        if attempts.keys() != expected or len(attempts) != len(benchmark._attempts):
            raise ValueError("missing or unexpected attempt")
        _check_prepared(benchmark)
        for job, record in attempts.items():
            _verified(job, record, env, benchmark._rules[job.case])
        end = utc()
        jobs, limitations = _reports(root, env["prepared"], end, rows, attempts)
        _write_new_json(root / "complete.json", {
            "original": root.name, "end": end, "files": _files(root),
        })
    except BaseException:
        _interrupted(benchmark, batches)
        raise

    # A study write failure must never mark a completed original interrupted.
    _write_study(root, {
        "run": root.name, "prepared": env["prepared"], "end": end,
        "report": "report.md", "complete_sha256": digest((root / "complete.json").read_bytes()),
        "variants": {key: value["sha256"] for key, value in env["variants"].items()},
        "cases": {key: value["input_sha256"] for key, value in env["cases"].items()},
        "token_order": ["cached_input", "uncached_input", "output"],
        "jobs": jobs, "limitations": limitations,
    })
    return {job: attempts[job] for job in benchmark.jobs if job in attempts}


def _diagnostic(record):
    for charge in reversed(record.get("judgments", ())):
        if "diagnostic" in charge:
            return dict(charge["diagnostic"], model=charge["model"], effort=charge["effort"],
                        criterion=charge["criterion"])
    return record.get("diagnostic")


def _interrupted(benchmark, batches):
    root = benchmark._run_dir
    try:
        attempts = _attempts(root, benchmark, fresh=True)
    except (OSError, ValueError, KeyError, TypeError):
        attempts = {}
    blocked = batches.blocked | batches.blocked_judges
    summary = {
        "end": utc(), "reason": batches.stop or ("unsupported" if blocked else "interrupted"),
        "blocked": sorted(blocked), "charged_or_reserved": batches.charged,
        "environment": digest(benchmark._environment),
        "attempts": {record["attempt_id"]: digest(canonical(record))
                     for job in benchmark.jobs if (record := attempts.get(job))},
        "jobs": [{"case": job.case, "variant": job.variant, "model": job.model,
                  "effort": job.effort, "repetition": job.repetition,
                  "status": attempts.get(job, {}).get("status", "unrun"),
                  "attempt": attempts.get(job, {}).get("attempt_id"),
                  "verdicts": attempts.get(job, {}).get("verdicts"),
                  "diagnostic": _diagnostic(attempts.get(job, {})),
                  "tokens": tokens(attempts.get(job, {}).get("usage"))}
                 for job in benchmark.jobs],
    }
    _write_new_json(root / "interrupted.json", summary)


def _check_prepared(benchmark):
    root = benchmark._run_dir
    env = json.loads((root / "environment.json").read_bytes())
    if (canonical(env) != benchmark._environment
            or _runtime_identity(_runtime_binaries()) != benchmark._runtime_identity):
        raise ValueError("prepared environment changed")
    for case, fields in env["cases"].items():
        _case_files(root, case, fields)
    for mounts, installation in benchmark._variants.values():
        check_snapshot(mounts, installation)
    for case, settings in benchmark._environments.items():
        expected = env["environments"][case]["dependencies"]
        if [_dependency_digest(path) for path, _ in settings.mounts] != expected:
            raise ValueError("dependency changed since preparation")
    return env


def _identity(environment):
    # Per-run inodes and preparation times change even for identical installations.
    del environment["prepared"]
    for case in environment["cases"]:
        environment["repetitions"].setdefault(case, 1)
    for variant in environment["variants"].values():
        del variant["mount_sha256"]
        for entry in variant["sources"]:
            # The host checkout path is provenance. The installed path and digest must match.
            del entry["source"]
    return canonical(environment)


def _verified(job, record, env, rules):
    """Return only supported verdicts. A missing verdict cannot establish coverage."""
    if (
        record["input_sha256"] != env["cases"][job.case]["input_sha256"]
        or record["variant_sha256"] != env["variants"][job.variant]["sha256"]
        or record["verdicts"].keys() != rules.keys()
    ):
        raise ValueError("attempt differs from plan")
    if record["status"] == "invalid":
        return {}
    if (
        record["status"] != "completed" or not record["session"]
        or record.get("actual_model", job.model) != job.model
        or record.get("actual_effort", job.effort) != job.effort
    ):
        raise ValueError("unexpected attempt configuration")
    active = {key for key, value in record["verdicts"].items() if value != "skipped"}
    if record["components"].keys() != active:
        raise ValueError("unexpected graded criteria")
    scores = {}
    for key, parts in rules.items():
        verdict = record["verdicts"][key]
        if verdict in ("skipped", "unverified"):
            continue
        components = record["components"][key]
        if components.keys() != {part["kind"] for part in parts}:
            raise ValueError("missing grading component")
        for kind, part in components.items():
            evidence = part["evidence"]
            if kind == "manual":
                if not isinstance(evidence, str) or not evidence.strip():
                    raise ValueError("missing manual evidence")
            elif evidence != {"case": job.case, "outcome": part["verdict"]}:
                raise ValueError("inconsistent executable evidence")
        combined = combine([part["verdict"] for part in components.values()])
        if verdict not in ("pass", "fail") or verdict != combined:
            raise ValueError("inconsistent verdict")
        scores[job, key] = verdict
    return scores


def classify_gate(benchmark, attempts, pair, before, after, members):
    """Compare one behavior across all its planned repetitions in one original."""
    if not members or before == after:
        raise ValueError("specify gate criteria and distinct variants")
    model, effort = pair
    if len({record["run_id"] for record in attempts.values() if record and record.get("run_id")}) > 1:
        raise ValueError("use one original")
    env = json.loads(benchmark._environment)

    def score(job, key):
        record = attempts.get(job)
        if not record or not record.get("run_id") or job not in benchmark._jobs:
            return None
        try:
            if _record_job(record) != job:
                return None
            return _verified(job, record, env, benchmark._rules[job.case]).get((job, key))
        except (KeyError, TypeError, AttributeError, ValueError):
            return None

    improved = gap = False
    for (case, key), required in members.items():
        if type(required) is not int or required < 1:
            raise ValueError("specify positive gate repetitions")
        planned = env["repetitions"].get(case, 0)
        gap |= planned != required
        for repetition in range(1, planned + 1):
            left = score(Job(case, model, effort, before, repetition), key)
            right = score(Job(case, model, effort, after, repetition), key)
            if (left, right) == ("pass", "fail"):
                return "regressed"
            gap |= None in (left, right)
            improved |= (left, right) == ("fail", "pass")
    if gap:
        return "inconclusive"
    return "improved" if improved else "preserved"


def _read(root, benchmark):
    marker = root / "complete.json"
    if (root / "interrupted.json").exists() or root.is_symlink() or marker.is_symlink() or not marker.is_file():
        return None
    data = marker.read_bytes()
    complete = json.loads(data)
    if complete.keys() != {"original", "end", "files"} or complete["original"] != root.name:
        return None
    if complete["files"] != _files(root):
        return None
    env = json.loads((root / "environment.json").read_bytes())
    start = datetime.fromisoformat(env["prepared"])
    end = datetime.fromisoformat(complete["end"])
    if _identity(env) != _identity(json.loads(benchmark._environment)):
        return None
    attempts = _attempts(root, benchmark)
    scores = {}
    for job, record in attempts.items():
        if not (start <= datetime.fromisoformat(record["start"]) <= datetime.fromisoformat(record["end"]) <= end):
            return None
        scores.update(_verified(job, record, env, benchmark._rules[job.case]))
    return digest(data), attempts, scores


def intact_original(benchmark, attempts):
    """Reject partial, mixed, altered and interrupted evidence for pruning passes."""
    for root in {benchmark._run_dir, *benchmark._runs.iterdir()}:
        if not attempts or root.name != next(iter(attempts.values())).get("run_id"):
            continue
        try:
            original = _read(root, benchmark)
            if original and original[1] == attempts:
                return True
        except (OSError, ValueError, KeyError, TypeError, AttributeError, RecursionError):
            continue
    return False


def prior_failures(benchmark, *, interrupted_only=False):
    """Read only verified failures from intact matching diagnostic records."""
    failures = set()
    for root in benchmark._runs.iterdir():
        marker = root / "interrupted.json"
        if root.is_symlink() or marker.is_symlink():
            continue
        try:
            if not marker.is_file():
                if not interrupted_only and (original := _read(root, benchmark)):
                    failures.update(key for key, verdict in original[2].items() if verdict == "fail")
                continue
            summary = json.loads(marker.read_bytes())
            env = json.loads((root / "environment.json").read_bytes())
            if (summary["environment"] != digest(canonical(env))
                    or _identity(env) != _identity(json.loads(benchmark._environment))):
                continue
            for job, record in _attempts(root, benchmark).items():
                if summary["attempts"].get(record["attempt_id"]) != digest(canonical(record)):
                    continue
                _case_files(root, job.case, env["cases"][job.case])
                verified = _verified(job, record, env, benchmark._rules[job.case])
                failures.update(key for key, verdict in verified.items() if verdict == "fail")
        except (OSError, ValueError, KeyError, TypeError, AttributeError, RecursionError):
            continue
    return failures


def history(benchmark, *, approved=None):
    """Offer sibling originals. Recheck all offers before accepting (run ID, digest)."""
    offers = {}
    selected = None
    if benchmark._attempts or (benchmark._run_dir / "started").exists():
        raise ValueError("choose history before starting a fresh run")
    _check_prepared(benchmark)
    prior = dict.fromkeys(prior_failures(benchmark, interrupted_only=True), "fail")
    required = {(job, key) for job in benchmark.jobs for key in benchmark._rules[job.case]}
    for root in benchmark._runs.iterdir():
        try:
            result = _read(root, benchmark)
        except (OSError, ValueError, KeyError, TypeError, AttributeError, RecursionError):
            continue
        if result is None:
            continue
        fingerprint, attempts, scores = result
        # Partial originals can veto reuse, never contribute to another run's coverage.
        for key, verdict in scores.items():
            if prior.setdefault(key, verdict) != verdict:
                raise ValueError("conflicting originals require a fresh run")
        if scores.keys() != required:
            continue
        offers[root.name] = fingerprint
        if approved == (root.name, fingerprint):
            selected = attempts
    if approved is None:
        return offers
    if selected is None:
        raise ValueError("approved original unavailable or changed")
    return selected
