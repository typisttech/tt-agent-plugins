"""Host-side benchmark helpers. Import from a reviewed, per-batch driver."""

import hashlib
import json
import os
import re
import shutil
import subprocess
import tempfile
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path

from benchmark_grading import combine, grading_rules, schedule, trace_grade
from benchmark_session import instruction_hashes, inventory, verify
from benchmark_tree import tree


def utc():
    return datetime.now(UTC).isoformat()


def digest(data):
    return hashlib.sha256(data).hexdigest()


def canonical(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode()


def _evaluation_path(source, relative):
    if "evals" in relative.parts:
        return True
    # Other plugins and sibling skills may execute their tests at runtime.
    if relative != Path("skills/benchmark-skill/tests"):
        return False
    manifest = Path(source) / "plugin.json"
    return manifest.is_file() and json.loads(manifest.read_bytes()).get("name") == "adapt-skill"


def stage_package(source, destination):
    """Copy a reviewed plugin into a fresh marketplace without its evaluation data."""

    source = Path(source)

    def exclude(folder, names):
        omitted = {".git", ".ruff_cache", ".pytest_cache", "__pycache__"}
        for name in set(names) - omitted:
            path = Path(folder) / name
            if _evaluation_path(source, path.relative_to(source)):
                omitted.add(name)
            elif path.is_symlink():
                raise ValueError(path)
        return omitted

    return shutil.copytree(source, destination, ignore=exclude)


def _case_digest(case):
    return digest(canonical({k: v for k, v in case.items() if k != "input_sha256"}))


def freeze(run, case, prompt, expected, criteria, fixture, grading, checks=None):
    """Snapshot one case. Use a dedicated checks directory for its full dependency set."""
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]*", case):
        raise ValueError(case)
    folder = Path(run) / "fixtures"
    folder.mkdir(parents=True, exist_ok=True)
    data = Path(fixture).read_bytes()
    with (folder / (case + ".json")).open("xb") as output:
        output.write(data)
    dest = Path(run) / "checks" / case
    if checks is not None:
        tree(checks)
        shutil.copytree(checks, dest, symlinks=True)
    else:
        dest.mkdir(parents=True)
    grading_rules(criteria, grading, dest)
    with (dest / "grading.json").open("xb") as output:
        output.write(canonical(grading))
    fields = {
        "prompt": prompt,
        "invoke_by_name": True,
        "expected": expected,
        "criteria": criteria,
        "fixture_sha256": digest(data),
        "grader_sha256": digest(canonical(tree(dest))),
    }
    return dict(fields, input_sha256=_case_digest(fields))


def materialize(fixture, work):
    """Create a new Git workspace with a clean base and optional unstaged edits."""
    spec = json.loads(Path(fixture).read_bytes())
    work = Path(work)
    work.mkdir(parents=True)
    if spec.keys() - {"files", "working_tree_changes", "modes", "skill_inputs"}:
        raise ValueError("unsupported fixture fields")
    inputs = spec.get("skill_inputs", [])
    if not isinstance(inputs, list) or not all(isinstance(p, str) for p in inputs):
        raise ValueError("expected a list of skill input paths")
    for name in inputs:
        path = Path(name)
        if (
            path.name != "SKILL.md"
            or not isinstance(spec["files"].get(name), str)
            or name in spec.get("working_tree_changes", {})
            or {".agents", ".codex", ".git"} & set(path.parts)
        ):
            raise ValueError(f"invalid skill input: {name}")
    modes = spec.get("modes", {})

    def write(files):
        for name, body in files.items():
            path = Path(name)
            if path.is_absolute() or set(path.parts) & {"..", ".git"} or str(path) != name:
                raise ValueError(name)
            target = work / path
            target.parent.mkdir(parents=True, exist_ok=True)
            if body is None:
                target.unlink()
            else:
                target.write_bytes(body.encode())
                target.chmod(modes.get(name, 0o644) & 0o777)

    def git(*args):
        subprocess.run(
            ["git", "-c", "user.name=Fixture", "-c", "user.email=test@example.invalid", *args],
            cwd=work,
            check=True,
            env={
                "PATH": os.environ["PATH"],
                "GIT_CONFIG_NOSYSTEM": "1",
                "GIT_CONFIG_GLOBAL": os.devnull,
            },
        )

    write(spec["files"])
    git("init", "-q", "--template=")
    git("add", "-f", ".")
    git("commit", "-qm", "fixture", "--allow-empty")
    write(spec.get("working_tree_changes", {}))
    return tuple(inputs)


@dataclass
class Environment:
    variables: dict = field(default_factory=dict)
    paths: tuple = ()
    writable: tuple = ()
    limits: dict = field(default_factory=dict)
    capabilities: dict = field(default_factory=dict)


def _configure_environment(prefix, env):
    for name, value in env.variables.items():
        if not re.fullmatch("[A-Za-z_][A-Za-z_0-9]*", name) or name in {
            "HOME",
            "CODEX_HOME",
            "PATH",
            "LD_PRELOAD",
            "LD_LIBRARY_PATH",
            "BASH_ENV",
            "ENV",
        }:
            raise ValueError("reserved environment variable")
        prefix += ["--setenv", name, str(value)]
    if any(
        not Path(path).is_absolute() or ":" in path or ".." in Path(path).parts
        for path in env.paths
    ):
        raise ValueError("use absolute binary directories")
    prefix += ["--setenv", "PATH", ":".join(("/runtime", "/usr/bin", "/bin", *env.paths))]
    for directory in env.writable:
        if not directory.startswith("/tmp/") or ".." in Path(directory).parts:
            raise ValueError("private writable directories must be under /tmp")
        prefix += ["--dir", directory]


def sandbox(work, *, home=None, checks=None, mounts=(), environment=None):
    """Linux command prefix. Use a dedicated home for inference, no home for grading."""
    prefix = [
        "bwrap",
        "--die-with-parent",
        "--unshare-all",
        "--clearenv",
        "--ro-bind",
        "/usr",
        "/usr",
        "--symlink",
        "usr/bin",
        "/bin",
        "--symlink",
        "usr/lib",
        "/lib",
        "--proc",
        "/proc",
        "--dev",
        "/dev",
        "--tmpfs",
        "/tmp",
        "--bind",
        str(Path(work).resolve()),
        "/work",
        "--chdir",
        "/work",
        "--setenv",
        "HOME",
        "/home",
        "--setenv",
        "PATH",
        "/runtime:/usr/bin:/bin",
    ]
    if Path("/lib64").exists():
        prefix += ["--symlink", "usr/lib64", "/lib64"]
    if home is not None:
        if checks is not None:
            raise ValueError("grading requires a separate sandbox")
        (Path(home) / ".codex").mkdir(parents=True, exist_ok=True)
        runtime = Path(shutil.which("codex")).resolve().parent
        prefix += [
            "--share-net",
            "--bind",
            str(Path(home).resolve()),
            "/home",
            "--setenv",
            "CODEX_HOME",
            "/home/.codex",
            "--ro-bind",
            str(runtime),
            "/runtime",
        ]
        for name in ("resolv.conf", "hosts", "ssl/certs"):
            path = "/etc/" + name
            if Path(path).exists():
                prefix += ["--ro-bind", path, path]
    else:
        prefix += ["--dir", "/home"]
        if checks is not None:
            prefix += ["--ro-bind", str(Path(checks).resolve()), "/checks"]
    for source, dest in mounts:
        prefix += ["--ro-bind", str(Path(source).resolve()), dest]
    env = environment or Environment()
    _configure_environment(prefix, env)
    return _apply_limits(prefix, env.limits)


def _apply_limits(prefix, limits):
    if not limits:
        return prefix
    options = []
    for key, value in limits.items():
        if key not in {"cpu", "as", "nofile", "fsize"} or type(value) is not int or value <= 0:
            raise ValueError("invalid process limit")
        options.append(f"--{key}={value}:{value}")
    return ["prlimit", *options, "--", *prefix]


def run(prefix, *argv, timeout=60, stdin_text=""):
    return subprocess.run(
        [*prefix, *argv],
        capture_output=True,
        text=True,
        timeout=timeout,
        check=True,
        input=stdin_text,
    ).stdout


def _grade(prefix, case, timeout=120, script="verify"):
    """Only a successful, explicit, case-bound verdict counts."""
    try:
        verdict = json.loads(run(prefix, "/checks/" + script, case, timeout=timeout))
    except (OSError, subprocess.SubprocessError, ValueError):
        return "unverified"
    for outcome in ("pass", "fail"):
        if verdict == {"case": case, "outcome": outcome}:
            return outcome
    return "unverified"


def check_grader(case, checks, controls, mounts=(), environment=None, script="verify"):
    """Exercise the grader on disposable fixtures, including an unknown ID."""
    if "pass" not in controls or set(controls) - {"pass", "fail"}:
        raise ValueError("provide a passing control and optional failing control")
    for outcome, fixture in [("unknown", controls["pass"]), *controls.items()]:
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp) / "work"
            materialize(fixture, work)
            prefix = sandbox(work, checks=checks, mounts=mounts, environment=environment)
            if outcome == "unknown":
                try:
                    run(prefix, "/checks/" + script, "unknown-" + case)
                except subprocess.CalledProcessError as error:
                    if error.returncode == 2:
                        continue
                raise ValueError("unknown IDs must exit 2")
            actual = _grade(prefix, case, script=script)
            if actual != outcome:
                raise ValueError(f"{case} control expected {outcome}, got {actual}")


def _check_skill_paths(prefix, trees, visible, skill_inputs=()):
    found = run(
        prefix,
        "find",
        "/",
        "(",
        "-path",
        "/proc",
        "-o",
        "-path",
        "/dev",
        ")",
        "-prune",
        "-o",
        "-iname",
        "SKILL.md",
        "-print",
    ).splitlines()
    expected = {
        root + "/" + name
        for root, files in trees.items()
        for name in files
        if name.endswith("/SKILL.md") or name == "SKILL.md"
    }
    # Reviewed task inputs may be read as files, never discovered as installed skills.
    allowed = expected | {"/work/" + name for name in skill_inputs}
    if set(found) != allowed or not set(visible.values()) <= expected:
        raise ValueError(f"unexpected skills: {set(found) ^ allowed}, visible={visible}")


def _check_installation(control, runtime, system, trees, visible, pins, extra):
    extra = extra or {}
    if control["runtime"] != runtime or trees[system] != control["trees"][system]:
        raise ValueError("runtime or built-ins changed")
    if control["visible"].keys() & extra.keys() or visible != control["visible"] | extra:
        raise ValueError(f"unexpected prompt inventory: {visible}")
    if bool(pins) != bool(extra):
        raise ValueError("missing expected skills")
    for root, source in pins.items():
        if trees[root] != tree(source):
            raise ValueError(f"installation differs from {source}")
        for path in trees[root]:
            if _evaluation_path(source, Path(path)):
                raise ValueError(f"remove {path} from the staged package before installation")


def preflight(
    prefix,
    prompt,
    hidden,
    probes=(),
    control=None,
    pins=None,
    extra=None,
    config=(),
    skill_inputs=(),
):
    """No inference. pins maps private install roots to reviewed source trees."""
    if not hidden or any(not Path(path).is_absolute() for path in hidden):
        raise ValueError("specify forbidden host paths")
    forbidden = ["/checks", "/home/.codex/AGENTS.md", "/home/.codex/AGENTS.override.md", *hidden]
    exposed = run(
        prefix,
        "python3",
        "-I",
        "-c",
        "import os,sys; print(next(filter(os.path.lexists, sys.argv[1:]), ''))",
        *map(str, forbidden),
    ).strip()
    if exposed:
        raise ValueError(f"unexpected access to {exposed}")
    tools = ["codex", "codex-code-mode-host", "codex-exec-server"]
    for tool in tools:
        run(prefix, tool, "--help")
    runtime = run(prefix, "sha256sum", *["/runtime/" + tool for tool in tools])
    versions = [run(prefix, *command) for command in probes]
    run(prefix, "sh", "-ec", "test -w /work && test -w /home/.codex && git --version")
    preview = json.loads(run(prefix, "codex", "debug", "prompt-input", *config, "--", prompt))
    (block,) = [
        c["text"]
        for m in preview
        if m.get("role") == "developer"
        for c in m.get("content", [])
        if "<skills_instructions>" in c.get("text", "")
    ]
    visible = inventory(block)
    system = "/home/.codex/skills/.system"
    pins = pins or {}
    # Compare all system files, including built-ins hidden from the model.
    roots = [system, *pins]
    scan = Path(__file__).with_name("benchmark_tree.py").read_text()
    trees = json.loads(run(prefix, "python3", "-I", "-", "/work", *roots, stdin_text=scan))
    workspace = trees.pop("/work")
    if not all(trees.values()):
        raise ValueError("empty skill installation")
    _check_skill_paths(prefix, trees, visible, skill_inputs)
    input_hashes = {name: workspace[name][0] for name in skill_inputs}
    if input_hashes:
        installed = {
            entry[0]
            for files in trees.values()
            for name, entry in files.items()
            if Path(name).name == "SKILL.md"
        }
        if control is None or installed.intersection(input_hashes.values()):
            raise ValueError("skill inputs must be independent of the installed skills")
    if control is None:
        if (
            pins
            or extra
            or not visible
            or any(not p.startswith(system + "/") for p in visible.values())
        ):
            raise ValueError("expected clean system control")
    else:
        _check_installation(control, runtime, system, trees, visible, pins, extra)
    return {
        "visible": visible,
        "skill_inputs": input_hashes,
        "workspace_sha256": digest(canonical(workspace)),
        "instructions": instruction_hashes(preview),
        "trees": trees,
        "runtime": runtime,
        "probes": versions,
        "inaccessible": list(map(str, hidden)),
        "checked": utc(),
    }


def _launch(prefix, prompt, model, effort, timeout=900):
    """Return private JSONL events for scoring. Never archive raw events."""
    if not model or not effort:
        raise ValueError("missing confirmed model or effort")
    started = utc()
    raw = run(
        prefix,
        "codex",
        "exec",
        "--json",
        "--model",
        model,
        "--effort",
        effort,
        "--sandbox",
        "workspace-write",
        "-",
        timeout=timeout,
        stdin_text=prompt,
    )
    events = [json.loads(line) for line in raw.splitlines()]
    if not events or events[-1]["type"] != "turn.completed":
        raise ValueError("incomplete session")
    return {
        "start": started,
        "end": utc(),
        "session": events[0]["thread_id"],
        "requested_model": model,
        "requested_effort": effort,
        "usage": events[-1].get("usage"),
        "events": events,
    }


@dataclass
class Job:
    case: str
    model: str
    effort: str
    work: Path
    home: Path
    probes: tuple = ()
    mounts: tuple = ()
    pins: dict = field(default_factory=dict)
    extra: dict = field(default_factory=dict)
    controls: dict = field(default_factory=dict)
    environment: Environment = field(default_factory=Environment)
    variant: str = "baseline"
    repetition: int = 1


def capabilities(job):
    """Exercise operations on a disposable copy with the same paths and permissions."""
    outcomes = {}
    if job.environment.capabilities:
        with tempfile.TemporaryDirectory() as tmp:
            work = shutil.copytree(job.work, Path(tmp) / "work", symlinks=True)
            home = shutil.copytree(job.home, Path(tmp) / "home", symlinks=True)
            prefix = sandbox(work, home=home, mounts=job.mounts, environment=job.environment)
            for name, command in job.environment.capabilities.items():
                if not name or not command or isinstance(command, str):
                    raise ValueError("supply capability name and command arguments")
                run(prefix, *command)
                outcomes[name] = "pass"
    return outcomes


def variant_digest(pins):
    """Identify the complete set of staged distributions and their install paths."""
    return digest(canonical({root: tree(source) for root, source in pins.items()}))


def _static_validation(job, validations):
    if bool(job.pins) == (job.variant == "baseline"):
        raise ValueError("baseline must be unpinned and variants must have pins")
    if not job.pins:
        return None
    fingerprint = variant_digest(job.pins)
    checks = (validations or {}).get(fingerprint)
    required = {"skills", "resources"}
    if any(
        (Path(source) / manifest).exists()
        for source in job.pins.values()
        for manifest in ("plugin.json", ".codex-plugin/plugin.json")
    ):
        required.add("package")
    if (
        not isinstance(checks, dict)
        or not required.issubset(checks)
        or any(verdict != "pass" for verdict in checks.values())
    ):
        raise ValueError(f"static validation missing or unsuccessful for {job.variant}")
    return {"sha256": fingerprint, "checks": checks.copy()}


def _verify_case(run_dir, job, case):
    if _case_digest(case) != case["input_sha256"]:
        raise ValueError("case changed after freezing")
    fixture = run_dir / "fixtures" / (job.case + ".json")
    checks = run_dir / "checks" / job.case
    if digest(fixture.read_bytes()) != case["fixture_sha256"]:
        raise ValueError("fixture changed")
    if digest(canonical(tree(checks))) != case["grader_sha256"]:
        raise ValueError("grader changed")
    grading = json.loads((checks / "grading.json").read_bytes())
    rules = grading_rules(case["criteria"], grading, checks)
    for key, parts in rules.items():
        for part in parts:
            if part["kind"] == "executable":
                controls = job.controls if grading["kind"] == "executable" else job.controls[key]
                check_grader(
                    job.case,
                    checks,
                    controls,
                    job.mounts,
                    job.environment,
                    part.get("script", "verify"),
                )
    return fixture, rules


def _invocation(case, job):
    """Return the invoked skill and exact prompt for this job."""
    task = case["prompt"]
    if case.get("invoke_by_name") is not True:
        raise ValueError("freeze a case with named invocation before preparing jobs")
    if job.variant == "baseline":
        return None, task
    expected = case["expected"]
    name = expected.get(job.variant) if isinstance(expected, dict) else expected
    if not isinstance(name, str) or not name or name not in job.extra:
        raise ValueError(f"missing or unknown skill invocation for {job.variant}")
    return name, f"${name} {task}"


def job_prompt(case, job):
    return _invocation(case, job)[1]


def prepare(run_dir, cases, jobs, control, hidden, *, validations=None):
    """Return launchers only after every instance and grader passes preflight."""
    run_dir = Path(run_dir)
    ready = []
    jobs = list(jobs)
    # Require validation for the entire plan before preparing even the baseline.
    validated = [_static_validation(job, validations) for job in jobs]
    homes = set()
    for job, validation in zip(jobs, validated, strict=True):
        home = Path(job.home).resolve()
        if home in homes:
            raise ValueError("reused private home")
        homes.add(home)
        if not job.model or not job.effort:
            raise ValueError("missing model or effort")
        case = cases[job.case]
        fixture, rules = _verify_case(run_dir, job, case)
        invoked, prompt = _invocation(case, job)
        skill_inputs = materialize(fixture, job.work)
        workspace_sha256 = digest(canonical(tree(job.work, modes=0o777)))
        prefix = sandbox(job.work, home=job.home, mounts=job.mounts, environment=job.environment)
        args = (
            prefix,
            prompt,
            [*hidden, run_dir.resolve()],
            job.probes,
            control,
            job.pins,
            job.extra,
            (
                "-c",
                "model=" + json.dumps(job.model),
                "-c",
                "model_reasoning_effort=" + json.dumps(job.effort),
            ),
            skill_inputs,
        )
        evidence = preflight(*args)
        if validation:
            installed = {root: evidence["trees"][root] for root in job.pins}
            if digest(canonical(installed)) != validation["sha256"]:
                raise ValueError("variant changed after static validation")
            evidence["static_validation"] = validation
        if evidence["workspace_sha256"] != workspace_sha256:
            raise ValueError("workspace differs from materialized fixture")
        evidence.update(
            pair=(job.model, job.effort),
            capabilities=capabilities(job),
            rules=rules,
            input_sha256=case["input_sha256"],
            invoked=invoked,
        )
        ready.append((job, evidence, args))
    return ready


def launch(prepared, timeout=900):
    job, evidence, args = prepared
    if (job.model, job.effort) != evidence["pair"]:
        raise ValueError("configuration changed after preflight")
    current = preflight(*args)
    for key in ("trees", "visible", "runtime", "workspace_sha256", "instructions"):
        if current[key] != evidence[key]:
            raise ValueError(f"preflight changed: {key}")
    started = utc()
    try:
        attempt = _launch(args[0], args[1], job.model, job.effort, timeout)
    except (OSError, subprocess.SubprocessError, KeyError, ValueError, IndexError) as exc:
        return {
            "status": "invalid",
            "start": started,
            "end": utc(),
            "error": type(exc).__name__,
            "requested_model": job.model,
            "requested_effort": job.effort,
        }
    attempt.update(verify(prepared, attempt))
    return attempt


def _matches_prepared_case(case, evidence, checks):
    return (
        case["input_sha256"] == evidence.get("input_sha256")
        and _case_digest(case) == case["input_sha256"]
        and digest(canonical(tree(checks))) == case["grader_sha256"]
    )


def grade(prepared, run_dir, cases, timeout=120, script="verify"):
    """Recheck grader identity and use an offline copy of the completed workspace."""
    job, evidence, _ = prepared
    checks = Path(run_dir) / "checks" / job.case
    if (
        Path(script).name != script
        or not _matches_prepared_case(cases[job.case], evidence, checks)
    ):
        return "unverified"
    with tempfile.TemporaryDirectory() as tmp:
        work = shutil.copytree(job.work, Path(tmp) / "work", symlinks=True)
        prefix = sandbox(work, checks=checks, mounts=job.mounts, environment=job.environment)
        return _grade(prefix, job.case, timeout, script)


def score(prepared, attempt, run_dir, cases, active, manual=None):
    """Return per-criterion verdicts. Keep component evidence for the report."""
    job, evidence, _ = prepared
    checks = Path(run_dir) / "checks" / job.case
    case = cases[job.case]
    if (
        attempt.get("status") != "completed"
        or (attempt.get("actual_model"), attempt.get("actual_effort")) != (job.model, job.effort)
        or attempt.get("input_sha256") != evidence["input_sha256"]
        or not _matches_prepared_case(case, evidence, checks)
    ):
        return dict.fromkeys(active, "unverified")
    verdicts = {}
    details = attempt.setdefault("components", {})
    for key in active:
        parts = details[key] = {}
        for part in evidence["rules"][key]:
            kind = part["kind"]
            if kind == "manual":
                verdict, reason = (
                    manual(key, part, prepared, attempt) if manual else ("unverified", "")
                )
                parts[kind] = {
                    "verdict": verdict if reason and verdict in ("pass", "fail") else "unverified",
                    "evidence": reason,
                }
            elif kind == "trace":
                parts[kind] = {"verdict": trace_grade(part, attempt)}
            else:
                parts[kind] = {
                    "verdict": grade(prepared, run_dir, cases, script=part.get("script", "verify"))
                }
        verdicts[key] = combine([p["verdict"] for p in parts.values()])
    return verdicts


def batch(
    ready,
    pairs,
    run_dir,
    cases,
    record,
    manual=None,
    timeout=900,
    *,
    impact_cases=(),
    pruning_cases=(),
    repetitions=None,
):
    """Launch only eligible jobs. Record every attempted session without private events."""

    def evaluate(prepared, active):
        attempt = launch(prepared, timeout)
        verdicts = score(prepared, attempt, run_dir, cases, active, manual)
        record(prepared[0], {k: v for k, v in attempt.items() if k != "events"}, verdicts)
        return verdicts

    return list(
        schedule(
            ready,
            pairs,
            evaluate,
            impact_cases=impact_cases,
            pruning_cases=pruning_cases,
            repetitions=repetitions,
        )
    )


def consistency(rows):
    """Format repeated batch results for report.md, using one final row per job."""
    groups = {}
    for job, verdicts in rows:
        key = job.case, job.variant, job.model, job.effort
        group = groups.setdefault(key, {})
        if job.repetition in group:
            raise ValueError("resolve retries before reporting a repetition")
        group[job.repetition] = verdicts

    lines = []
    for key, group in sorted(groups.items()):
        if len(group) < 2:
            continue
        scores = []
        outcomes = {}
        for number, verdicts in sorted(group.items()):
            for criterion, verdict in verdicts.items():
                outcomes.setdefault(criterion, []).append(verdict)
            values = list(verdicts.values())
            passed = values.count("pass")
            graded = passed + values.count("fail")
            score = f"{passed}/{graded}" if graded else "no verified verdicts"
            for status in ("unverified", "skipped"):
                if count := values.count(status):
                    score += f" ({count} {status})"
            scores.append(f"R{number} {score}")
        mixed = [cid for cid, seen in outcomes.items() if "pass" in seen and "fail" in seen]
        sparse = [
            cid for cid, seen in outcomes.items() if seen.count("pass") + seen.count("fail") < 2
        ]
        lines.append(
            f"- {' / '.join(key)} — {', '.join(scores)}. "
            f"Criteria with both passes and failures — {', '.join(mixed) or 'none observed'}."
        )
        if sparse:
            lines[-1] += f" Fewer than two verified verdicts — {', '.join(sparse)}."
    return "\n".join(lines)
