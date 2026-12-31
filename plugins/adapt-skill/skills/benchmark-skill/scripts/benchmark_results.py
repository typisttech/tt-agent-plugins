"""Use an authorized archive or run fresh jobs, then report their outcomes."""

import csv
import json
import os
import re
import tempfile
from collections import Counter, defaultdict
from copy import deepcopy
from dataclasses import asdict, replace
from datetime import datetime
from itertools import combinations
from pathlib import Path
from urllib.parse import quote

from benchmark import _case_files, attempt_digest, canonical, digest
from benchmark_driver import Job
from benchmark_grading import combine, grading_rules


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
        self.path = Path(path).resolve()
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
        self.failures = defaultdict(set)
        self._criterion_keys = {}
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
                try:
                    self._mark_failures(job, record.get("inherited_failures", ()))
                except (AttributeError, KeyError, OSError, TypeError, ValueError):
                    self.damaged.add(source)
                else:
                    self.attempts[job.case, job.model, job.effort, job.repetition].append((job, source, record))
            else:
                self.damaged.add(source)
        self.damaged.update((self._seen_paths | expected) - present)
        self._seen_paths.update(path for path in present if path != self.path / "attempts")
        reuse_path = self.path / "reuse.json"
        if reuse_path.exists() or reuse_path.is_symlink():
            try:
                # Read only this archive's local record of failures. Its
                # archive pointer is not authorization to open another run.
                reuse = _read_object(reuse_path)
                if reuse["run_id"] != self.saved["run_id"]:
                    raise ValueError("reuse selections belong to a different benchmark run")
                for entry in reuse["selections"]:
                    job = Job(**entry["job"])
                    self._mark_failures(job, entry.get("inherited_failures", ()))
                    for observation in entry["observed"].values():
                        self._mark_failures(job, observation["failures"])
            except (AttributeError, KeyError, OSError, TypeError, ValueError):
                self.damaged.add(reuse_path)

    def _mark_failures(self, job, criteria):
        if not isinstance(criteria, (tuple, list)) or not all(isinstance(key, str) for key in criteria):
            raise ValueError("invalid inherited failure criteria")
        if not criteria:
            return
        if job.case not in self._criterion_keys:
            case = self.saved["cases"][job.case]
            _, checks = _case_files(self.path, job.case, case)
            grading = _read_object(checks / "grading.json")
            self._criterion_keys[job.case] = set(grading_rules(case["criteria"], grading, checks))
        if not set(criteria) <= self._criterion_keys[job.case]:
            raise ValueError("inherited failure is outside the frozen criteria")
        variant = self.saved["variants"][job.variant]["sha256"]
        self.failures[job.case, job.model, job.effort, job.repetition, variant].update(criteria)

    def _inventory_stamp(self):
        names = ("attempts", "attempts.txt", "environment.json", "reuse.json")
        return tuple(self._file_stamp(self.path / name) for name in names)

    @staticmethod
    def _file_stamp(path):
        try:
            info = path.lstat()
            return info.st_ino, info.st_mtime_ns, info.st_ctime_ns
        except OSError:
            return None

    def _compatible_variant(self, job):
        try:
            case = self.current["cases"][job.case]
            environment = self.current["environments"][job.case].get("reuse_sha256")
            saved = self.saved
            if (
                not environment or environment != saved["environments"][job.case]["reuse_sha256"]
                or self.current["timeout"] != saved["timeout"]
                or case["input_sha256"] != saved["cases"][job.case]["input_sha256"]
                or [job.model, job.effort] not in saved["pairs"]
                or job.repetition > saved["repetitions"].get(job.case, 1)
            ):
                return None
            return self.current["variants"][job.variant]["sha256"]
        except (AttributeError, KeyError, TypeError, ValueError):
            return None

    def inherited_failures(self, job):
        variant = self._compatible_variant(job)
        return self.failures.get((job.case, job.model, job.effort, job.repetition, variant), set())

    def matching_attempts(self, job):
        variant = self._compatible_variant(job)
        if variant is None:
            return []
        try:
            saved = self.saved
            for root, snapshot in ((self.path, saved["cases"][job.case]), (self.current_dir, self.current["cases"][job.case])):
                _case_files(root, job.case, snapshot)
            matches = []
            for saved_job, source, record in self.attempts[job.case, job.model, job.effort, job.repetition]:
                saved_variant = saved["variants"][saved_job.variant]
                if saved_variant["sha256"] != variant:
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
    """Run fresh jobs, review an archive, or fill approved gaps in a reviewed plan."""

    def __init__(self, benchmark, *, approved_archive=None, fill_gaps=False):
        if approved_archive is not None and fill_gaps:
            raise ValueError("review the archive before approving live gap filling")
        self._benchmark = benchmark
        self.jobs = benchmark.jobs
        self.rules = benchmark.rules
        self._reuse_path = benchmark.run_dir / "reuse.json"
        self._review_archive = approved_archive is not None
        self._fill_gaps = fill_gaps
        self._archive = _Archive(approved_archive, benchmark) if self._review_archive else None
        self._reused = {}
        self._eligible_gaps = {}
        self._observed = {}
        self._inherited = {}
        self._pruning_rows = {}
        self._load_reuse()
        if fill_gaps and not self._reused:
            raise ValueError("review and save the archive selections before filling gaps")

    def _load_reuse(self):
        if not (self._reuse_path.exists() or self._reuse_path.is_symlink()):
            return
        state = _read_object(self._reuse_path)
        if state["run_id"] != self._benchmark.manifest["run_id"]:
            raise ValueError("reuse selections belong to a different benchmark run")
        archive = None
        if state["archive"] is not None:
            archive = (self._benchmark.run_dir / state["archive"]).resolve()
            if self._archive is None:
                self._archive = _Archive(archive, self._benchmark)
            elif self._archive.path != archive:
                raise ValueError("use a new run directory to select a different archive")
        reused = {}
        for entry in state["selections"]:
            job = Job(**entry["job"])
            if job not in self.jobs:
                raise ValueError("reuse selection is outside the prepared plan")
            active = tuple(entry["active"])
            gaps = tuple(entry["gaps"])
            result = self._unverified(job, active, entry["gap"])
            if not set(gaps) <= set(active):
                raise ValueError("reuse gap is outside the reviewed criteria")
            attempt_id, checksum = entry["attempt_id"], entry["checksum"]
            if attempt_id is not None:
                if archive is None or not self._attempt_key_valid(attempt_id, checksum):
                    raise ValueError("invalid original attempt identity in reuse selection")
                source = archive / "attempts" / (attempt_id + ".json")
            else:
                source = None
            reused[job] = (source, result, checksum)
            self._eligible_gaps[job] = gaps
            observed = entry["observed"]
            if not all(self._attempt_key_valid(key, record["checksum"])
                       and set(record["criteria"]) <= self.rules[job.case].keys()
                       and set(record["failures"]) <= set(record["criteria"])
                       for key, record in observed.items()):
                raise ValueError("invalid reviewed attempt identity in reuse selection")
            self._observed[job] = observed
            inherited = entry.get("inherited_failures", [])
            if not isinstance(inherited, list) or not set(inherited) <= self.rules[job.case].keys():
                raise ValueError("invalid inherited failure criteria in reuse selection")
            self._inherited[job] = set(inherited)
        self._reused = reused
        self._pruning_rows = {Job(**entry["job"]): entry["verdicts"] for entry in state.get("pruning_rows", [])}

    @staticmethod
    def _attempt_key_valid(attempt_id, checksum):
        return re.fullmatch(r"[a-f0-9]{32}", attempt_id) and re.fullmatch(r"[a-f0-9]{64}", checksum)

    @staticmethod
    def _attempt_keys(verified):
        return {
            path.stem: {"checksum": record["attempt_sha256"],
                        "criteria": sorted(key for key, verdict in verdicts.items() if verdict in _VERIFIED),
                        "failures": sorted(key for key, verdict in verdicts.items() if verdict == "fail")}
            for path, record, verdicts in verified
        }

    def _history_available(self, job, active, observed):
        for key, previous in self._observed.get(job, {}).items():
            required = set(previous["criteria"]).intersection(active)
            if required:
                current = observed.get(key)
                if current is None or current["checksum"] != previous["checksum"] or not required <= set(current["criteria"]):
                    return False
        return True

    def _merge_history(self, job, observed):
        history = deepcopy(self._observed.get(job, {}))
        for key, current in observed.items():
            previous = history.setdefault(key, current)
            if previous["checksum"] == current["checksum"]:
                for field in ("criteria", "failures"):
                    previous[field] = sorted(set(previous[field]) | set(current[field]))
        return history

    def _remember(self, job, source, result, gaps, observed, inherited, checksum=None):
        self._load_reuse()
        observed = self._merge_history(job, observed)
        self._reused[job] = (source, result, checksum)
        self._eligible_gaps[job] = tuple(gaps)
        self._observed[job] = observed
        self._inherited.setdefault(job, set()).update(inherited)
        self._save_reuse()

    def _save_reuse(self):
        root = self._benchmark.run_dir
        state = {
            "run_id": self._benchmark.manifest["run_id"],
            "archive": os.path.relpath(self._archive.path, root) if self._archive else None,
            "selections": [
                {"job": asdict(identity), "active": self._active(value["verdicts"]),
                 "gaps": self._eligible_gaps[identity],
                 "attempt_id": path.stem if path else None, "checksum": sha, "gap": value.get("gap"),
                 "observed": self._observed[identity], "inherited_failures": sorted(self._inherited[identity])}
                for identity, (path, value, sha) in self._reused.items()
            ],
            "pruning_rows": [{"job": asdict(job), "verdicts": verdicts} for job, verdicts in self._pruning_rows.items()],
        }
        pending = tempfile.NamedTemporaryFile(dir=root, delete=False)
        try:
            with pending:
                pending.write(canonical(state) + b"\n")
            os.replace(pending.name, self._reuse_path)
        finally:
            Path(pending.name).unlink(missing_ok=True)

    @staticmethod
    def _active(verdicts):
        return tuple(key for key, verdict in verdicts.items() if verdict != "skipped")

    def _unverified(self, job, active, gap=None):
        if not active or len(set(active)) != len(active) or set(active) - self.rules[job.case].keys():
            raise ValueError("specify unique, eligible active criteria")
        return {"status": "missing", "gap": gap,
                "verdicts": dict.fromkeys(self.rules[job.case], "skipped") | dict.fromkeys(active, "unverified")}

    def run(self, job):
        if not self._review_archive and not self._fill_gaps:
            self._load_reuse()
            if self._reused:
                raise ValueError("use explicit gap filling after confirming live jobs for a reviewed run")
            return self._benchmark.run(job)
        self._load_reuse()
        identity = Job(job.case, job.model, job.effort, job.variant, job.repetition)
        if identity not in self.jobs:
            raise ValueError("job is outside the prepared plan")
        rules = self.rules[job.case]
        active = tuple(rules) if job.active is None else tuple(job.active)
        planned = self._unverified(job, active)
        if self._fill_gaps:
            return self._run_gaps(identity, planned)

        verified, issue, inherited, observed = self._reviewed_attempts(identity, active)
        if not self._history_available(identity, active, observed):
            planned["gap"] = issue or "Reviewed archive attempts or their inputs are missing or changed"
            self._remember(identity, None, planned, (key for key in active if key not in inherited), observed, inherited)
            return deepcopy(planned)
        if len(verified) != 1:
            planned["gap"] = issue or ("Multiple verified attempts for the same repetition"
                                       if verified else "No compatible verdict")
            self._remember(identity, None, planned, (key for key in active if key not in inherited), observed, inherited)
            return deepcopy(planned)
        path, record, verdicts = verified[0]
        if any(source == path and other != identity for other, (source, _, _) in self._reused.items()):
            planned["gap"] = "Original attempt already used for another job"
            self._remember(identity, None, planned, (key for key in active if key not in inherited), observed, inherited)
            return deepcopy(planned)
        result = {**record, "verdicts": planned["verdicts"] | verdicts}
        del result["attempt_sha256"]
        self._remember(identity, path, planned, (key for key in active if verdicts[key] == "unverified" and key not in inherited),
                       observed, inherited, record["attempt_sha256"])
        return deepcopy(result)

    def _reviewed_attempts(self, job, active):
        verified, issue = self._archive.verified_attempts(job, self.rules[job.case], active)
        # History tracks intact evidence even when a later conflict blocks its use.
        observed = self._attempt_keys(verified)
        inherited = self._inherited.get(job, set()) | self._archive.inherited_failures(job)
        affected = inherited.intersection(active)
        if not affected:
            return verified, issue, inherited, observed
        screened = []
        for path, record, verdicts in verified:
            verdicts = verdicts | dict.fromkeys(affected, "unverified")
            if set(verdicts.values()) & _VERIFIED:
                screened.append((path, record, verdicts))
        issue = issue or f"Selected archive records inherited failures for {', '.join(sorted(affected))}"
        return screened, issue, inherited, observed

    def _checked_reuse(self, job, requested=()):
        source, result, checksum = self._reused[job]
        active = self._active(result["verdicts"])
        inspect = tuple(dict.fromkeys((*active, *requested)))
        verified, issue, inherited, observed = self._reviewed_attempts(job, inspect)
        if inherited != self._inherited[job]:
            self._inherited[job] = inherited
            self._save_reuse()
        if not self._history_available(job, inspect, observed):
            gap = issue or "Reviewed archive attempts or their inputs are missing or changed"
            return None, {**result, "gap": gap}, verified, False
        history = self._merge_history(job, observed)
        if history != self._observed[job]:
            self._observed[job] = history
            self._save_reuse()
        selected = [(path, attempt, verdicts) for path, attempt, verdicts in verified
                    if any(verdicts.get(key) in _VERIFIED for key in active)]
        if source and len(selected) == 1:
            path, attempt, verdicts = selected[0]
            if (path, attempt["attempt_sha256"]) == (source, checksum):
                current = {key: verdicts[key] for key in active}
                return source, {**attempt, "verdicts": result["verdicts"] | current, "gap": issue}, verified, True
        if len(selected) > 1:
            issue = "Multiple verified attempts for the same repetition"
        elif source and not issue:
            issue = "Original attempt or its inputs are missing or changed"
        return None, {**result, "gap": issue or result["gap"]}, verified, True

    def _run_gaps(self, job, planned):
        if job not in self._reused:
            return {**planned, "gap": "Job was outside the archive review"}
        active = self._active(planned["verdicts"])
        approved = set(self._eligible_gaps[job])
        _, selected, historical, complete = self._checked_reuse(job, active)
        inherited = self._inherited[job]
        approved.difference_update(inherited)
        verdicts = planned["verdicts"]
        self._combine_gap_verdicts(verdicts, selected["verdicts"], active)
        history_failures = {
            key for key in active if any(previous.get(key) == "fail" for _, _, previous in historical)
        }
        if not complete or self._archive.damaged:
            return self._incomplete_gaps(planned, history_failures,
                                         selected["gap"] or "Archived attempt history is incomplete")

        root = self._benchmark.run_dir
        manifest = self._benchmark.manifest
        manifest_sha256 = digest(canonical(manifest))
        if not _manifest_intact(root / "environment.json", manifest_sha256):
            raise ValueError("prepared run configuration is missing or changed")
        _case_files(root, job.case, manifest["cases"][job.case])
        try:
            registered = _attempt_inventory(root)
        except (OSError, ValueError):
            return self._incomplete_gaps(planned, history_failures)
        missing = registered.copy()
        damaged = False
        for attempted, path, record in _attempts(root):
            missing.discard(path)
            if (
                path not in registered or attempted not in self.jobs
                or not _record_intact(record, record.get("attempt_sha256"))
                or not _belongs_to_run(record, attempted, manifest, manifest_sha256)
            ):
                damaged = True
                continue
            if attempted != job:
                continue
            previous = _fresh_result(job, record, self.rules[job.case], manifest, manifest_sha256, path in registered, None)
            if previous["status"] == "completed":
                self._combine_gap_verdicts(verdicts, previous["verdicts"], active)
        if missing or damaged:
            return self._incomplete_gaps(planned, history_failures)
        gaps = tuple(key for key in active if key in approved and verdicts[key] == "unverified")
        if gaps:
            observed_failures = {key for observed in self._observed[job].values() for key in observed["failures"]}
            result = self._benchmark.run(replace(job, active=gaps), inherited_failures=inherited | observed_failures)
            if result["status"] == "completed":
                self._combine_gap_verdicts(verdicts, result["verdicts"], active)
        for key in set(active) - approved:
            if selected["verdicts"][key] == "unverified" and verdicts[key] == "pass":
                verdicts[key] = "unverified"
        verdicts.update(dict.fromkeys(history_failures, "fail"))
        gap = selected["gap"] if inherited.intersection(active) else None
        return {**planned, "gap": gap, "status": "completed" if set(verdicts.values()) & _VERIFIED else "missing"}

    def _incomplete_gaps(self, planned, history_failures, issue="Current attempt history is incomplete"):
        verdicts = planned["verdicts"]
        for key in self._active(verdicts):
            verdicts[key] = "fail" if key in history_failures or verdicts[key] == "fail" else "unverified"
        status = "completed" if "fail" in verdicts.values() else "missing"
        return {**planned, "status": status, "gap": issue}

    @staticmethod
    def _combine_gap_verdicts(verdicts, fresh, active):
        for key in active:
            if fresh[key] == "fail" or verdicts[key] == "unverified" and fresh[key] == "pass":
                verdicts[key] = fresh[key]

    def pruning_failures(self):
        """Keep verified baseline failures binding across fresh pruning passes."""
        if self._review_archive or self._fill_gaps:
            return {}
        return fresh_pruning_failures(self._benchmark, self.rules)

    def write_report(self, rows=None):
        """Summarize every attempt and each unmeasured job in the current plan."""
        self._load_reuse()
        root = self._benchmark.run_dir
        if rows is not None:
            self._pruning_rows = dict(rows)
            self._save_reuse()
        outcomes = self._pruning_rows
        if self._archive:
            self._archive.refresh()
        fresh, damaged, manifest_intact = _fresh_attempts(self._benchmark, self.rules)
        records = []
        for job in self.jobs:
            skipped = {key for key, verdict in outcomes.get(job, {}).items() if verdict == "skipped"}
            fresh_rows = []
            for source, result in fresh[job]:
                row = _row(root, job, source, result, "current")
                row["verdicts"] = row["verdicts"] | dict.fromkeys(skipped, "skipped")
                fresh_rows.append(row)
            records.extend(fresh_rows)
            if self._archive and job in self._reused:
                prior_failures = sorted({key for record in self._observed[job].values() for key in record["failures"]})
                source, result, verified, complete = self._checked_reuse(job, prior_failures)
                for path, attempt, verdicts in verified:
                    if path == source:
                        verdicts = {key: value for key, value in verdicts.items() if result["verdicts"][key] == "skipped"}
                    records.extend(_historical_rows(root, job, path, attempt, verdicts, skipped))
                if source:
                    prior = {key: verdict for key, verdict in result["verdicts"].items() if key in skipped}
                    records.extend(_historical_rows(root, job, source, result, prior, skipped))
                verdicts = {
                    key: "skipped" if key in skipped else verdict
                    for key, verdict in result["verdicts"].items()
                }
                result = {**result, "verdicts": verdicts}
                if source and not (set(verdicts.values()) & _VERIFIED):
                    source = None
                    result = {**result, "status": "missing", "usage": None, "attempt_id": None,
                              "gap": "Pruning skipped the verified archived criteria"}
                active = set(self._active(verdicts))
                historical_failure = any(previous.get(key) == "fail" for _, _, previous in verified for key in active)
                if not source and all(verdict == "skipped" for verdict in verdicts.values()):
                    result = {**result, "status": "skipped", "gap": None}
                elif (
                    not source and complete and not damaged and not self._archive.damaged
                    and not historical_failure and not self._inherited[job].intersection(active)
                    and _covers_gap(fresh_rows, verdicts)
                ):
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
    covered = {key for row in rows if row["status"] == "completed"
               for key, verdict in row["verdicts"].items() if verdict in _VERIFIED}
    return bool(active) and active <= covered


def _historical_rows(root, job, path, attempt, verdicts, skipped):
    for status, keys in (("completed", verdicts.keys() - skipped), ("historical", verdicts.keys() & skipped)):
        subset = {key: verdicts[key] for key in verdicts if key in keys}
        if set(subset.values()) & _VERIFIED:
            yield _row(root, job, path, {**attempt, "status": status, "verdicts": subset}, "archive")


def _fresh_attempts(benchmark, rules):
    root = benchmark.run_dir
    manifest = benchmark.manifest
    manifest_sha256 = digest(canonical(manifest))
    manifest_intact = _manifest_intact(root / "environment.json", manifest_sha256)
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
        if job not in benchmark.jobs:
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
    for job, attempts in fresh.items():
        fresh[job] = [
            (path, _fresh_result(job, record, rules[job.case], manifest, manifest_sha256,
                                 path in expected, issues[job.case]))
            for path, record in attempts
        ]
    return fresh, damaged, manifest_intact


def fresh_pruning_failures(benchmark, rules):
    fresh, damaged, _ = _fresh_attempts(benchmark, rules)
    if damaged:
        raise ValueError("Current attempt history is incomplete")
    failures = defaultdict(set)
    for job, attempts in fresh.items():
        for _, attempt in attempts:
            if attempt["status"] == "invalid" and attempt.get("gap"):
                raise ValueError(attempt["gap"])
            if job.variant == "baseline" and attempt["status"] == "completed":
                failures[job].update(key for key, verdict in attempt["verdicts"].items() if verdict == "fail")
    return failures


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
    if status not in {"completed", "historical"}:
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
        evidence = [row for row in records if row["origin"] in {"reused", "archive"} and row["evidence"]]
        if evidence:
            lines += ["## Archive provenance", ""]
            for row in evidence:
                slot = " / ".join(_label(row[key]) for key in ("case", "variant", "repetition"))
                link = quote(row["evidence"])
                lines.append(f"- {slot} · [{row['attempt_id']}]({link}) · {row['start']} to {row['end']}")
            lines.append("")
    lines += ["## Behavioral outcomes", "",
              "| Model | Effort | Variant | Origin | Repetition | Pass | Fail | Unverified | Skipped |",
              "| --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: |"]
    quality = defaultdict(Counter)
    statuses = Counter()
    coverage = defaultdict(Counter)
    usage = defaultdict(list)
    for row in records:
        statuses[row["origin"], row["status"]] += 1
        if not row["case"] or row["status"] in {"historical", "resolved"}:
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
        if row["status"] == "completed" and row["origin"] in {"current", "reused"}:
            group = configurations[row["model"], row["effort"]]
            group[row["variant"]][row["case"], row["repetition"]].append(row)
    comparisons = []
    for configuration, variants in sorted(configurations.items()):
        order = sorted((name for name in variant_order if name in variants), key=lambda name: name != "baseline")
        for before, after in combinations(order, 2):
            left, right = variants[before], variants[after]
            by_origin = defaultdict(list)
            for key in left.keys() & right.keys():
                left_attempts, right_attempts = left[key], right[key]
                matches = _match_criteria(left_attempts, right_attempts)
                # Usage measures the whole attempt, so split evidence has no
                # attempt-level delta.
                usage = (left_attempts[0], right_attempts[0]) if len(left_attempts) == len(right_attempts) == 1 else None
                for origins, verdicts in matches.items():
                    by_origin[origins].append((verdicts, usage))
            for (first_origin, second_origin), pairs in sorted(by_origin.items()):
                origin = first_origin if first_origin == second_origin else f"{first_origin} to {second_origin}"
                values = (*configuration, origin, before, after, *_compare_pairs(pairs))
                comparisons.append("| " + " | ".join(map(_label, values)) + " |")
    if not comparisons:
        return []
    return [
        "", "## Matched variant comparisons", "",
        "Token deltas are second variant minus first, with the number of measured pairs in parentheses. "
        "Each case and repetition contributes criteria with one verified verdict per variant. "
        "Token deltas require one completed attempt per variant. "
        "Mixed comparisons identify the origin of each side in order.", "",
        "| Model | Effort | Origin | First | Second | Pairs | Gains | Losses | Same | Cached Δ | Uncached Δ | Output Δ |",
        "| --- | --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
        *comparisons,
    ]


def _match_criteria(first_attempts, second_attempts):
    def observations(attempts):
        found = defaultdict(list)
        for attempt in attempts:
            for key, verdict in attempt["verdicts"].items():
                if verdict in _VERIFIED:
                    found[key].append((attempt["origin"], verdict))
        return found

    left, right = observations(first_attempts), observations(second_attempts)
    matches = defaultdict(Counter)
    for key in left.keys() & right.keys():
        if len(left[key]) == len(right[key]) == 1:
            (first_origin, first), = left[key]
            (second_origin, second), = right[key]
            matches[first_origin, second_origin][first, second] += 1
    return matches


def _compare_pairs(pairs):
    counts = Counter()
    for verdicts, _ in pairs:
        counts.update(verdicts)
    gain, loss = counts["fail", "pass"], counts["pass", "fail"]
    unchanged = counts["pass", "pass"] + counts["fail", "fail"]
    usage_pairs = [usage for _, usage in pairs if usage is not None]
    deltas = []
    for field in _TOKEN_FIELDS:
        observed = [after[field] - before[field] for before, after in usage_pairs
                    if before[field] is not None and after[field] is not None]
        deltas.append(f"{sum(observed):+,} ({len(observed)})" if observed else "unknown")
    return len(pairs), gain, loss, unchanged, *deltas
