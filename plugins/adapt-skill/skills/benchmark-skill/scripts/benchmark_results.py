"""Use an authorized archive or run fresh jobs, then report their outcomes."""

import csv
import json
import os
import re
from collections import Counter, defaultdict
from copy import deepcopy
from datetime import datetime
from itertools import combinations
from pathlib import Path
from urllib.parse import quote

from benchmark import _case_files, attempt_digest, canonical, digest
from benchmark_driver import Job
from benchmark_grading import combine


_VERIFIED = {"pass", "fail"}
_TOKEN_FIELDS = ("cached_input_tokens", "uncached_input_tokens", "output_tokens")


def token_usage(usage):
    """Preserve distinct counters, with None for unavailable measurements."""
    usage = usage if isinstance(usage, dict) else {}

    def count(key):
        value = usage.get(key)
        return value if type(value) is int and value >= 0 else None

    total = count("input_tokens")
    cached = count("cached_input_tokens")
    uncached = None
    if total is not None and cached is not None:
        if cached <= total:
            uncached = total - cached
        else:
            cached = None
    return dict(zip(_TOKEN_FIELDS, (cached, uncached, count("output_tokens")), strict=True))


def _read_object(path):
    if path.is_symlink() or not path.is_file():
        raise ValueError(f"expected a regular archive file at {path}")
    value = json.loads(path.read_bytes())
    if not isinstance(value, dict):
        raise ValueError(f"expected an archive object at {path}")
    return value


def _attempts(run_dir):
    directory = run_dir / "attempts"
    if directory.is_symlink() or not directory.is_dir():
        yield None, directory, None
        return
    for path in sorted(directory.glob("*.json")):
        try:
            record = _read_object(path)
            if path.stem == record["attempt_id"] and re.fullmatch(r"[a-f0-9]{32}", path.stem):
                job = Job(record["case"], record["requested_model"], record["requested_effort"],
                          record["variant"], record["repetition"])
                if type(job.repetition) is int and all(
                    isinstance(value, str) for value in (job.case, job.model, job.effort, job.variant)
                ):
                    yield job, path, record
                    continue
        except (KeyError, OSError, TypeError, ValueError):
            pass
        yield None, path, None


def _attempt_inventory(root):
    path = root / "attempts.txt"
    if path.is_symlink() or not path.is_file():
        raise ValueError(f"expected a regular attempt inventory at {path}")
    text = path.read_text(encoding="ascii")
    ids = text.splitlines()
    if (text and not text.endswith("\n")) or len(ids) != len(set(ids)) or any(
        not re.fullmatch(r"[a-f0-9]{32}", attempt) for attempt in ids
    ):
        raise ValueError(f"invalid attempt inventory at {path}")
    return {root / "attempts" / f"{attempt}.json" for attempt in ids}


def _record_intact(record, expected):
    return isinstance(expected, str) and record.get("attempt_sha256") == expected == attempt_digest(record)


def _source_intact(source, expected):
    try:
        return not source.parent.is_symlink() and _record_intact(_read_object(source), expected)
    except (OSError, ValueError):
        return False


def _recorded_verdict(record, job, key, rules):
    try:
        parts = record["components"][key]
        if parts.keys() != {rule["kind"] for rule in rules}:
            return "unverified"
        for kind, part in parts.items():
            verdict, evidence = part["verdict"], part["evidence"]
            if verdict not in _VERIFIED:
                return "unverified"
            if kind == "manual" and not (isinstance(evidence, str) and evidence.strip()):
                return "unverified"
            if kind == "executable" and evidence != {"case": job.case, "outcome": verdict}:
                return "unverified"
        verdict = combine([part["verdict"] for part in parts.values()])
        if verdict == record["verdicts"][key]:
            return verdict
    except (AttributeError, KeyError, TypeError, ValueError):
        pass
    return "unverified"


def _belongs_to_run(record, job, manifest, manifest_sha256):
    try:
        variant = manifest["variants"][job.variant]
        return (
            record["run_id"] == manifest["run_id"]
            and record["manifest_sha256"] == manifest_sha256
            and record["timeout"] == manifest["timeout"]
            and record["input_sha256"] == manifest["cases"][job.case]["input_sha256"]
            and record["variant_sha256"] == variant["sha256"]
            and record["mount_sha256"] == variant["mount_sha256"]
            and record["environment_sha256"] == manifest["environments"][job.case]["reuse_sha256"]
        )
    except (KeyError, TypeError):
        return False


def _manifest_intact(path, expected):
    try:
        return digest(canonical(_read_object(path))) == expected
    except (OSError, ValueError):
        return False


def _completed(record, job):
    try:
        start, end = (datetime.fromisoformat(record[key]) for key in ("start", "end"))
        response = record["final_response"]
        return (
            record["status"] == "completed" and start.utcoffset() is not None
            and end.utcoffset() is not None and start <= end
            and (response is None or isinstance(response, str))
            and isinstance(record.get("session"), str) and bool(record["session"])
            and record.get("actual_model", job.model) == job.model
            and record.get("actual_effort", job.effort) == job.effort
        )
    except (KeyError, TypeError, ValueError):
        return False


class _Archive:
    def __init__(self, path, benchmark):
        self.path = Path(path).resolve(strict=True)
        if self.path == benchmark.run_dir:
            raise ValueError("select a prior benchmark archive")
        self.current_dir = benchmark.run_dir
        self.current = benchmark.manifest
        self.current_digest = digest(canonical(self.current))
        self.benchmark = benchmark
        self._seen_paths = set()
        self.refresh()

    def refresh(self):
        self.inventory_stamp = self._inventory_stamp()
        self.attempts = defaultdict(list)
        self.damaged = set()
        present = set()
        try:
            expected = _attempt_inventory(self.path)
        except (OSError, ValueError):
            expected = set()
            self.damaged.add(self.path / "attempts.txt")
        try:
            self.saved = _read_object(self.path / "environment.json")
        except (OSError, ValueError):
            self.saved = {}
            self.damaged.add(self.path / "environment.json")
        saved_sha256 = digest(canonical(self.saved))
        for job, source, record in _attempts(self.path):
            present.add(source)
            if (
                source in expected and record and _record_intact(record, record.get("attempt_sha256"))
                and _belongs_to_run(record, job, self.saved, saved_sha256)
            ):
                self.attempts[job.case, job.model, job.effort, job.repetition].append((job, source, record))
            else:
                self.damaged.add(source)
        self.damaged.update((self._seen_paths | expected) - present)
        self._seen_paths.update(path for path in present if path != self.path / "attempts")

    def _inventory_stamp(self):
        names = ("attempts", "attempts.txt", "environment.json")
        return tuple(self._file_stamp(self.path / name) for name in names)

    @staticmethod
    def _file_stamp(path):
        try:
            info = path.lstat()
            return info.st_ino, info.st_mtime_ns, info.st_ctime_ns
        except OSError:
            return None

    def matching_attempts(self, job):
        case = self.current["cases"][job.case]
        variant = self.current["variants"][job.variant]
        environment = self.current["environments"][job.case].get("reuse_sha256")
        try:
            saved = self.saved
            saved_case = saved["cases"][job.case]
            if (
                not environment or environment != saved["environments"][job.case]["reuse_sha256"]
                or self.current["timeout"] != saved["timeout"]
                or case["input_sha256"] != saved_case["input_sha256"]
                or [job.model, job.effort] not in saved["pairs"]
                or job.repetition > saved["repetitions"].get(job.case, 1)
            ):
                return []
            for root, snapshot in ((self.path, saved_case), (self.current_dir, case)):
                _case_files(root, job.case, snapshot)
            matches = []
            for saved_job, source, record in self.attempts[job.case, job.model, job.effort, job.repetition]:
                saved_variant = saved["variants"][saved_job.variant]
                if saved_variant["sha256"] != variant["sha256"]:
                    continue
                if _completed(record, job):
                    matches.append((source, record))
            return matches
        except (AttributeError, KeyError, OSError, TypeError, ValueError):
            return []

    def verified_attempts(self, job, rules, active):
        if self._inventory_stamp() != self.inventory_stamp:
            self.refresh()
        if self.damaged:
            return [], "Archive contains unreadable, missing, or damaged attempt records"
        if not _manifest_intact(self.current_dir / "environment.json", self.current_digest):
            return [], "Prepared run configuration is missing or changed"
        try:
            self.benchmark.check_runtime_inputs(job)
        except (OSError, ValueError) as error:
            return [], f"Prepared runtime inputs changed: {error}"
        verified = []
        for path, record in self.matching_attempts(job):
            if not _source_intact(path, record["attempt_sha256"]):
                self.damaged.add(path)
                return [], "Archive contains unreadable, missing, or damaged attempt records"
            verdicts = {key: _recorded_verdict(record, job, key, rules[key]) for key in active}
            if set(verdicts.values()) & _VERIFIED:
                verified.append((path, record, verdicts))
        return verified, None


class Results:
    """A benchmark driver with an opt-in, reuse-only path and one report writer."""

    def __init__(self, benchmark, *, approved_archive=None):
        self._benchmark = benchmark
        self.jobs = benchmark.jobs
        self.rules = benchmark.rules
        self._archive = (
            _Archive(approved_archive, benchmark) if approved_archive is not None else None
        )
        self._reused = {}

    def run(self, job):
        if self._archive is None:
            return self._benchmark.run(job)
        identity = Job(job.case, job.model, job.effort, job.variant, job.repetition)
        if identity not in self.jobs:
            raise ValueError("job is outside the prepared plan")
        rules = self.rules[job.case]
        active = tuple(rules) if job.active is None else tuple(job.active)
        if not active or len(set(active)) != len(active) or set(active) - rules.keys():
            raise ValueError("specify unique, eligible active criteria")
        planned = dict.fromkeys(rules, "skipped") | dict.fromkeys(active, "unverified")

        verified, issue = self._archive.verified_attempts(job, rules, active)
        if len(verified) != 1:
            gap = issue or ("Multiple verified attempts for the same repetition" if verified else "No compatible verdict")
            result = {"status": "missing", "verdicts": planned, "gap": gap}
            self._reused[identity] = (None, result, None)
            return deepcopy(result)
        path, record, verdicts = verified[0]
        if any(source == path and other != identity for other, (source, _, _) in self._reused.items()):
            result = {"status": "missing", "verdicts": planned,
                      "gap": "Original attempt already used for another job"}
            self._reused[identity] = (None, result, None)
            return deepcopy(result)
        result = {**record, "verdicts": planned | verdicts}
        del result["attempt_sha256"]
        self._reused[identity] = (path, result, record["attempt_sha256"])
        return deepcopy(result)

    def write_report(self, rows=()):
        """Summarize every attempt and each unmeasured job in the current plan."""
        root = self._benchmark.run_dir
        manifest = self._benchmark.manifest
        manifest_sha256 = digest(canonical(manifest))
        manifest_intact = _manifest_intact(root / "environment.json", manifest_sha256)
        outcomes = dict(rows)
        if self._archive:
            self._archive.refresh()
        fresh = defaultdict(list)
        damaged = set()
        try:
            expected = _attempt_inventory(root)
        except (OSError, ValueError):
            expected = set()
            damaged.add(root / "attempts.txt")
        missing = expected.copy()
        for job, path, record in _attempts(root):
            missing.discard(path)
            if job not in self.jobs:
                damaged.add(path)
            else:
                fresh[job].append((path, record))
        damaged.update(missing)
        fresh_cases = {job.case for job in fresh}
        issues = dict.fromkeys(fresh_cases, None if manifest_intact else "Prepared run configuration is missing or changed")
        if manifest_intact:
            for case in fresh_cases:
                try:
                    _case_files(root, case, manifest["cases"][case])
                except (KeyError, OSError, TypeError, ValueError) as error:
                    issues[case] = f"Frozen case inputs are missing or changed: {error}"
        records = []
        for job in self.jobs:
            fresh_rows = []
            for source, result in fresh[job]:
                result = _fresh_result(job, result, self.rules[job.case], manifest, manifest_sha256,
                                       source in expected, issues[job.case])
                fresh_rows.append(_row(root, job, source, result, "current"))
            records.extend(fresh_rows)
            if self._archive and job in self._reused:
                source, result, checksum = self._reused[job]
                active = tuple(key for key, verdict in result["verdicts"].items() if verdict != "skipped")
                verified, issue = self._archive.verified_attempts(job, self.rules[job.case], active)
                conflicting = len(verified) > 1
                if source:
                    if len(verified) != 1 or (verified[0][0], verified[0][1]["attempt_sha256"]) != (source, checksum):
                        gap = issue or ("Multiple verified attempts for the same repetition" if conflicting
                                        else "Original attempt or its inputs are missing or changed")
                        source = None
                        result = {**result, "status": "missing", "usage": None, "gap": gap}
                elif issue:
                    result = {**result, "gap": issue}
                if conflicting:
                    for path, attempt, verdicts in verified:
                        historic = {**attempt, "verdicts": verdicts}
                        records.append(_row(root, job, path, historic, "archive"))
                    result = {**result, "gap": "Multiple verified attempts for the same repetition"}
                elif not source and _covers_gap(fresh_rows, result["verdicts"]):
                    result = {**result, "status": "resolved", "gap": f"Fresh result covers archive gap. {result['gap']}"}
                records.append(_row(root, job, source, result, "reused" if source else "gap"))
            elif not fresh[job]:
                verdicts = outcomes.get(job, dict.fromkeys(self.rules[job.case], "unverified"))
                skipped = all(value == "skipped" for value in verdicts.values())
                result = {"status": "skipped" if skipped else "missing", "verdicts": verdicts}
                records.append(_row(root, job, None, result, "plan"))
        records.extend(_damaged_row(root, source, "current") for source in sorted(damaged))
        if self._archive:
            records.extend(_damaged_row(root, source, "archive") for source in sorted(self._archive.damaged))
        variant_order = tuple(dict.fromkeys(job.variant for job in self.jobs))
        _write_reports(root, records, self._archive, variant_order, manifest_intact)


def _covers_gap(rows, verdicts):
    active = {key for key, verdict in verdicts.items() if verdict != "skipped"}
    return any(row["status"] == "completed" and all(row["verdicts"].get(key) in _VERIFIED for key in active)
               for row in rows)


def _fresh_result(job, record, rules, manifest, manifest_sha256, registered, inputs_issue):
    issue = None
    if not _record_intact(record, record.get("attempt_sha256")):
        issue = "Attempt checksum is missing or changed"
    elif not _belongs_to_run(record, job, manifest, manifest_sha256):
        issue = "Attempt does not match the prepared run"
    elif not registered:
        issue = "Attempt is absent from the run inventory"
    if issue:
        return {**record, "status": "invalid", "usage": None, "verdicts": dict.fromkeys(rules, "unverified"),
                "gap": issue}
    if inputs_issue:
        verdicts = {key: "skipped" if record["verdicts"].get(key) == "skipped" else "unverified" for key in rules}
        return {**record, "status": "invalid", "verdicts": verdicts, "gap": inputs_issue}
    if record["status"] != "completed":
        return record
    if not _completed(record, job):
        return {**record, "status": "invalid", "usage": None, "verdicts": dict.fromkeys(rules, "unverified"),
                "gap": "Attempt lacks verified completion metadata"}
    declared = record["verdicts"]
    verdicts = {
        key: "skipped" if declared.get(key) == "skipped" else _recorded_verdict(record, job, key, parts)
        for key, parts in rules.items()
    }
    checked = {**record, "verdicts": verdicts}
    if verdicts != declared:
        checked["gap"] = "One or more verdicts lack matching component evidence"
    return checked


def _row(root, job, source, result, origin):
    status = result["status"]
    verdicts = result["verdicts"]
    if status != "completed":
        verdicts = {key: "skipped" if value == "skipped" else "unverified"
                    for key, value in verdicts.items()}
    return {
        "case": job.case, "model": job.model, "effort": job.effort, "variant": job.variant,
        "repetition": job.repetition, "origin": origin, "status": status,
        "attempt_id": result.get("attempt_id"), "session": result.get("session"),
        "actual_model": result.get("actual_model"), "actual_effort": result.get("actual_effort"),
        "start": result.get("start"), "end": result.get("end"),
        "evidence": os.path.relpath(source, root) if source else "",
        "note": result.get("gap", result.get("error")),
        **token_usage(result.get("usage")), "verdicts": verdicts,
    }


def _damaged_row(root, source, origin):
    unknown_job = Job("", "", "", "", None)
    record = {"status": "invalid", "verdicts": {}, "attempt_id": source.stem,
              "gap": f"Unreadable, missing, or damaged attempt record at {os.path.relpath(source, root)}"}
    return _row(root, unknown_job, None, record, origin)


def _label(value):
    return str(value).replace("\n", " ").replace("\r", " ").replace("|", "&#124;")


def _write_reports(root, records, archive, variant_order, manifest_intact):
    with (root / "results.csv").open("w", newline="", encoding="utf-8") as output:
        writer = csv.DictWriter(output, fieldnames=list(records[0]))
        writer.writeheader()
        for row in records:
            writer.writerow({**row, "verdicts": json.dumps(row["verdicts"], sort_keys=True)})

    links = ["[Attempts and verdicts](results.csv)"]
    if manifest_intact:
        links.insert(0, "[Frozen inputs and configuration](environment.json)")
    if (root / "cases.md").is_file():
        links.insert(0, "[Cases and rubrics](cases.md)")
    lines = ["# Benchmark results", "", " · ".join(links), ""]
    if archive:
        href = quote(os.path.relpath(archive.path, root))
        lines += [f"Evidence reuse used the [selected archive]({href}/).", ""]
    lines += ["## Behavioral outcomes", "",
              "| Model | Effort | Variant | Origin | Repetition | Pass | Fail | Unverified | Skipped |",
              "| --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: |"]
    quality = defaultdict(Counter)
    statuses = Counter()
    coverage = defaultdict(Counter)
    usage = defaultdict(list)
    for row in records:
        statuses[row["origin"], row["status"]] += 1
        if not row["case"] or row["status"] == "resolved":
            continue
        configuration = (row["model"], row["effort"], row["variant"], row["origin"])
        quality[(*configuration, row["repetition"])].update(row["verdicts"].values())
        for key, verdict in row["verdicts"].items():
            coverage[(row["model"], row["effort"], row["variant"], row["case"], key)][verdict] += 1
        if row["attempt_id"] and row["origin"] in {"current", "reused"}:
            usage[configuration].append(row)
    for keys, counts in sorted(quality.items()):
        values = (*keys, counts["pass"], counts["fail"], counts["unverified"], counts["skipped"])
        lines.append("| " + " | ".join(map(_label, values)) + " |")
    lines += ["", "### Job and attempt coverage", ""]
    lines.extend(f"- {origin}, {status} — {count}" for (origin, status), count in sorted(statuses.items()))
    for row in records:
        if row["note"]:
            slot = " / ".join(_label(row[key]) for key in ("model", "effort", "variant", "case", "repetition"))
            note = f"{slot} — {row['note']}" if row["case"] else row["note"]
            lines.append(f"- {_label(note)}")
    for keys, counts in sorted(coverage.items()):
        if counts["pass"] and counts["fail"]:
            lines.append(f"- Mixed verdicts for {' / '.join(map(_label, keys))}")
        if counts["pass"] + counts["fail"] < 2:
            lines.append(f"- Fewer than two verified verdicts for {' / '.join(map(_label, keys))}")

    if any(not row["case"] and row["origin"] == "current" for row in records):
        lines += ["", "Matched comparisons require readable records for all current attempts."]
    else:
        lines += _matched_outcomes(records, variant_order)
    lines += ["", "## Measured token usage", "",
              "Each cell shows the sum of available counts and the number of attempts with a count. "
              "Current totals include recorded usage from invalid attempts. "
              "Reused totals cover accepted archived attempts.", "",
              "| Model | Effort | Variant | Origin | Attempts | Cached input | Uncached input | Output |",
              "| --- | --- | --- | --- | ---: | ---: | ---: | ---: |"]
    for keys, attempts in sorted(usage.items()):
        values = [*keys, len(attempts)]
        for field in _TOKEN_FIELDS:
            counts = [row[field] for row in attempts if row[field] is not None]
            values.append(f"{sum(counts):,} ({len(counts)}/{len(attempts)})" if counts else "unknown")
        lines.append("| " + " | ".join(map(_label, values)) + " |")
    (root / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def _matched_outcomes(records, variant_order):
    configurations = defaultdict(lambda: defaultdict(lambda: defaultdict(list)))
    for row in records:
        if row["status"] == "completed":
            group = configurations[row["model"], row["effort"]]
            group[row["variant"]][row["case"], row["repetition"]].append(row)
    comparisons = []
    for configuration, variants in sorted(configurations.items()):
        order = sorted((name for name in variant_order if name in variants), key=lambda name: name != "baseline")
        for before, after in combinations(order, 2):
            left, right = variants[before], variants[after]
            by_origin = defaultdict(list)
            for key in left.keys() & right.keys():
                if len(left[key]) == len(right[key]) == 1:
                    first, second = left[key][0], right[key][0]
                    if "archive" not in (first["origin"], second["origin"]):
                        by_origin[first["origin"], second["origin"]].append((first, second))
            for (first_origin, second_origin), pairs in sorted(by_origin.items()):
                origin = first_origin if first_origin == second_origin else f"{first_origin} to {second_origin}"
                values = (*configuration, origin, before, after, *_compare_pairs(pairs))
                comparisons.append("| " + " | ".join(map(_label, values)) + " |")
    if not comparisons:
        return []
    return [
        "", "## Matched variant comparisons", "",
        "Token deltas are second variant minus first, with the number of measured pairs in parentheses. "
        "A pair requires one completed attempt on each side for the same case and repetition. "
        "Mixed comparisons identify the origin of each side in order.", "",
        "| Model | Effort | Origin | First | Second | Pairs | Gains | Losses | Same | Cached Δ | Uncached Δ | Output Δ |",
        "| --- | --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
        *comparisons,
    ]


def _compare_pairs(pairs):
    counts = Counter()
    for first, second in pairs:
        for key in first["verdicts"].keys() & second["verdicts"].keys():
            counts[first["verdicts"][key], second["verdicts"][key]] += 1
    gain, loss = counts["fail", "pass"], counts["pass", "fail"]
    unchanged = counts["pass", "pass"] + counts["fail", "fail"]
    deltas = []
    for field in _TOKEN_FIELDS:
        observed = [b[field] - a[field] for a, b in pairs if a[field] is not None and b[field] is not None]
        deltas.append(f"{sum(observed):+,} ({len(observed)})" if observed else "unknown")
    return len(pairs), gain, loss, unchanged, *deltas
