"""One coordinator per fresh run. Only the current batch enters the executor."""

import hashlib
import re
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import timezone
from email.utils import parsedate_to_datetime
from threading import Lock, Semaphore


_DELAY = r"(?:retry.after|try again in)[^a-z0-9]{0,12}"
_PART = re.compile(r"(\d+(?:\.\d+)?)\s*(ms|h(?:rs?|ours?)?|m(?:ins?|inutes?)?|s(?:ecs?|econds?)?)(?![a-z])\s*")
_DELAY_VALUE = re.compile(_DELAY + rf"(?:(?:{_PART.pattern})+|\d+(?:\.\d+)?)")


def _cooldown(text):
    start = re.search(_DELAY, text)
    if not start:
        return 60
    value = text[start.end():].partition("\n")[0].strip()
    if re.match(r"[a-z]{3,9},? ", value):
        try:
            date = parsedate_to_datetime(value.upper())
            if date.tzinfo is None:
                date = date.replace(tzinfo=timezone.utc)
            return max(0, date.timestamp() - time.time())
        except (ValueError, OverflowError, OSError):
            return 60
    units = {"h": 3600, "m": 60, "s": 1, "ms": .001}
    pos = 0
    seconds = 0
    while match := _PART.match(value, pos):
        amount, unit = match.groups()
        seconds += float(amount) * units.get(unit, units[unit[0]])
        pos = match.end()
    if pos:
        return seconds
    number = re.match(r"\d+(?:\.\d+)?", value)
    if number and not value[number.end():].lstrip()[:1].isalpha():
        return float(number[0])
    return 60


def diagnose(message):
    """Classify provider diagnostics without retaining free text."""
    text = message.lower()[:8192]
    # A numeric delay can look like an HTTP status.
    status_text = _DELAY_VALUE.sub(" ", text)
    for category, pattern in (
        ("infrastructure", r"insufficient[_ -]quota|billing"),
        ("rate", r"\b429\b"),
        ("unsupported", r"model_not_found|unsupported model|unknown model|"
                        r"model.*(?:not supported|does not exist|not found|unavailable for)"),
        ("infrastructure", r"\b(401|403|407|5\d\d)\b|unauthori|forbidden|authenticat|api key|quota|"
                           r"connection (refused|reset)|dns|certificate|network|failed to connect|"
                           r"error sending request|proxy error|bwrap:|invalid config|missing environment|"
                           r"failed to lookup|name resolution|no route to host|tls handshake|login required"),
        ("rate", r"rate.limit|too many requests"),
    ):
        if re.search(pattern, status_text):
            result = {"category": category}
            if category == "rate":
                result["cooldown"] = _cooldown(text)
            return result
    normalized = re.sub(r"[a-f0-9-]{12,}|\d+", "#", text)
    signature = hashlib.sha256(normalized.encode(errors="replace")).hexdigest()[:16]
    return {"category": "ambiguous", "signature": signature}


class Batches:
    def __init__(self, budget=None, *, workers=4, per_model=None, allowance=5):
        self.per_model = dict(per_model or {})
        if any(type(n) is not int or n < 1 for n in (workers, *self.per_model.values())):
            raise ValueError("use positive worker counts")
        if type(allowance) is not int or allowance < 0:
            raise ValueError("use nonnegative reporting seconds")
        self.workers = workers
        self.limit = budget.jobs if budget else None
        self.deadline = time.monotonic() + budget.seconds - allowance if budget else None
        self.charged = 0
        self.stop = None
        self.blocked = set()
        self.blocked_judges = set()
        self.connected = set()
        self.previous = {}
        self.cooldown = 0
        self.lock = Lock()
        self.gate = Lock()
        self.judges = Semaphore(2)
        self.human = Lock()

    def timeout(self, requested):
        return requested if self.deadline is None else min(requested, self.deadline - time.monotonic())

    def reserve(self, *, judge=None):
        # Serialize admission, but let in-flight failures update the limit during a wait.
        with self.gate:
            while True:
                with self.lock:
                    if self.stop or judge in self.blocked_judges:
                        return False
                    if self.limit is not None and self.charged >= self.limit:
                        return False
                    delay = self.cooldown
                    if delay >= self.timeout(float("inf")):
                        self.stop = "rate cooldown exceeds time limit" if delay else "time limit"
                        return False
                    if not delay:
                        self.charged += 1
                        return True
                    self.cooldown = 0
                time.sleep(delay)

    def signal(self, diagnostic, *, judge=None):
        """Apply shared failures before releasing a worker or judge slot."""
        with self.lock:
            category = diagnostic.get("category")
            if category == "infrastructure":
                self.stop = "shared infrastructure"
            elif category == "rate":
                self.workers = max(1, self.workers // 2)
                self.cooldown = max(self.cooldown, diagnostic["cooldown"])
            if judge is not None:
                if category == "unsupported":
                    self.blocked_judges.add(judge)
                self._streak(diagnostic, judge)

    def _streak(self, diagnostic, judge=None):
        signature = diagnostic.get("signature")
        if signature and self.previous.get(judge) == signature:
            self.stop = "repeated diagnostic"
        self.previous[judge] = signature

    def dispatch(self, benchmark, pending, related):
        """Jobs in a pruning group share a lock only within this batch."""
        results = {}
        while pending and not self.stop:
            batch, busy, counts = [], set(), Counter()
            for job in pending:
                if (job.model, job.effort) in self.blocked:
                    continue
                environment = benchmark.environment_key(job.case)
                if environment not in self.connected and batch:
                    break
                keys = {(job.case, key) for key in job.active}
                scoped = set().union(*(related.get(k, ()) for k in keys))
                if busy & scoped or counts[job.model] >= self.per_model.get(job.model, self.workers):
                    continue
                if not self.reserve():
                    if not batch and not self.stop:
                        self.stop = "job limit"
                    break
                batch.append(job)
                counts[job.model] += 1
                busy.update(scoped)
                if environment not in self.connected or len(batch) == self.workers:
                    break
            if not batch:
                break
            with ThreadPoolExecutor(max_workers=len(batch)) as pool:
                futures = {j: pool.submit(benchmark.run, j, batches=self) for j in batch}
            for job, future in futures.items():
                record = results[job] = future.result()
                pending.remove(job)
                diagnostic = record.get("diagnostic", {})
                category = diagnostic.get("category")
                if record.get("phase") == "setup":
                    self.charged -= 1
                elif record["status"] == "completed" or category in {"rate", "unsupported"}:
                    self.connected.add(benchmark.environment_key(job.case))
                if category == "unsupported":
                    self.blocked.add((job.model, job.effort))
                self._streak(diagnostic)
        return results
