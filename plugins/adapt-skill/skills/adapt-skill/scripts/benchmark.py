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


def utc():
    return datetime.now(UTC).isoformat()


def digest(data):
    return hashlib.sha256(data).hexdigest()


def canonical(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode()


def tree(root):
    """Pin paths, contents and executable bits. Reject links and special files."""
    root = Path(root)
    if root.is_symlink() or not root.is_dir():
        raise ValueError(root)
    files = {}
    for path in root.rglob("*"):
        if path.is_symlink() or not (path.is_dir() or path.is_file()):
            raise ValueError(path)
        if path.is_file():
            files[str(path.relative_to(root))] = [
                digest(path.read_bytes()),
                path.stat().st_mode & 0o111,
            ]
    return files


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
    if grading["kind"] not in ("manual", "executable"):
        raise ValueError(grading)
    if grading["kind"] == "executable" and not os.access(dest / "verify", os.X_OK):
        raise ValueError("missing verify")
    if grading["kind"] == "manual" and not (grading.get("evaluator") and grading.get("rubric")):
        raise ValueError("missing evaluator configuration or rubric")
    with (dest / "grading.json").open("xb") as output:
        output.write(canonical(grading))
    fields = {
        "prompt": prompt,
        "expected": expected,
        "criteria": criteria,
        "fixture_sha256": digest(data),
        "grader_sha256": digest(canonical(tree(dest))),
    }
    return dict(fields, input_sha256=digest(canonical(fields)))


def materialize(fixture, work):
    """Create a new Git workspace with a clean base and optional unstaged edits."""
    spec = json.loads(Path(fixture).read_bytes())
    work = Path(work)
    work.mkdir(parents=True)
    if spec.keys() - {"files", "working_tree_changes", "modes"}:
        raise ValueError("unsupported fixture fields")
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


def sandbox(work, *, home=None, checks=None, mounts=()):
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
    return prefix


def run(prefix, *argv, timeout=60, stdin_text=""):
    return subprocess.run(
        [*prefix, *argv],
        capture_output=True,
        text=True,
        timeout=timeout,
        check=True,
        input=stdin_text,
    ).stdout


def _grade(prefix, case, timeout=120):
    """Only a successful, explicit, case-bound verdict counts."""
    try:
        verdict = json.loads(run(prefix, "/checks/verify", case, timeout=timeout))
    except (OSError, subprocess.SubprocessError, ValueError):
        return "invalid"
    for outcome in ("pass", "fail"):
        if verdict == {"case": case, "outcome": outcome}:
            return outcome
    return "invalid"


def check_grader(case, checks, controls, mounts=()):
    """Exercise the grader on disposable fixtures, including an unknown ID."""
    if "pass" not in controls or set(controls) - {"pass", "fail"}:
        raise ValueError("provide a passing control and optional failing control")
    for outcome, fixture in [("unknown", controls["pass"]), *controls.items()]:
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp) / "work"
            materialize(fixture, work)
            prefix = sandbox(work, checks=checks, mounts=mounts)
            if outcome == "unknown":
                try:
                    run(prefix, "/checks/verify", "unknown-" + case)
                except subprocess.CalledProcessError as error:
                    if error.returncode == 2:
                        continue
                raise ValueError("unknown IDs must exit 2")
            actual = _grade(prefix, case)
            if actual != outcome:
                raise ValueError(f"{case} control expected {outcome}, got {actual}")


def inventory(block):
    """Parse the skills block from a preview or initial session message."""
    roots = dict(re.findall(r"^- `([^\x60]+)` = `([^\x60]+)`$", block, re.MULTILINE))
    entries = {}
    for line in (
        block.split("### Available skills\n", 1)[1].split("</skills_instructions>")[0].splitlines()
    ):
        if not line.strip():
            continue
        match = re.fullmatch(r"- (.+): \(file: ([^/]+)/(.+)\)", line)
        if not match or match[1] in entries:
            raise ValueError(f"unknown or duplicate skill: {line}")
        entries[match[1]] = roots[match[2]] + "/" + match[3]
    return entries


def preflight(prefix, prompt, hidden, probes=(), control=None, pins=None, extra=None):
    """No inference. pins maps private install roots to reviewed source trees."""
    if not hidden or any(not Path(path).is_absolute() for path in hidden):
        raise ValueError("specify forbidden host paths")
    for path in ["/checks", *hidden]:
        run(
            prefix,
            "python3",
            "-I",
            "-c",
            "import os,sys; sys.exit(int(os.path.lexists(sys.argv[1])))",
            str(path),
        )
    tools = ["codex", "codex-code-mode-host", "codex-exec-server"]
    for tool in tools:
        run(prefix, tool, "--help")
    runtime = run(prefix, "sha256sum", *["/runtime/" + tool for tool in tools])
    versions = [run(prefix, *command) for command in probes]
    run(prefix, "sh", "-ec", "test -w /work && test -w /home/.codex && git --version")
    preview = json.loads(run(prefix, "codex", "debug", "prompt-input", "--", prompt))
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
    scan = """
import hashlib, json, os, pathlib, sys
trees = {}
for root in sys.argv[1:]:
    files = trees[root] = {}
    for p in pathlib.Path(root).rglob('*'):
        if p.is_symlink(): raise ValueError(p)
        if p.is_file():
            files[str(p.relative_to(root))] = [hashlib.sha256(p.read_bytes()).hexdigest(), p.stat().st_mode & 0o111]
    if not files: raise ValueError(root)
print(json.dumps(trees))
"""
    trees = json.loads(run(prefix, "python3", "-I", "-c", scan, *roots))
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
    if set(found) != expected or not set(visible.values()) <= expected:
        raise ValueError(f"unexpected skills: {set(found) ^ expected}, visible={visible}")
    if control is None:
        if (
            pins
            or extra
            or not visible
            or any(not p.startswith(system + "/") for p in visible.values())
        ):
            raise ValueError("expected clean system control")
    else:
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
    return {
        "visible": visible,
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


def prepare(run_dir, cases, jobs, control, hidden):
    """Return launchers only after every instance and grader passes preflight."""
    run_dir = Path(run_dir)
    ready = []
    homes = set()
    for job in jobs:
        home = Path(job.home).resolve()
        if home in homes:
            raise ValueError("reused private home")
        homes.add(home)
        if not job.model or not job.effort:
            raise ValueError("missing model or effort")
        case = cases[job.case]
        fixture = run_dir / "fixtures" / (job.case + ".json")
        checks = run_dir / "checks" / job.case
        if digest(fixture.read_bytes()) != case["fixture_sha256"]:
            raise ValueError("fixture changed")
        if digest(canonical(tree(checks))) != case["grader_sha256"]:
            raise ValueError("grader changed")
        grading = json.loads((checks / "grading.json").read_bytes())
        if grading["kind"] == "executable":
            check_grader(job.case, checks, job.controls, job.mounts)
        materialize(fixture, job.work)
        prefix = sandbox(job.work, home=job.home, mounts=job.mounts)
        args = (
            prefix,
            case["prompt"],
            [*hidden, run_dir.resolve()],
            job.probes,
            control,
            job.pins,
            job.extra,
        )
        evidence = preflight(*args)
        ready.append((job, evidence, args))
    return ready


def launch(prepared, timeout=900):
    job, evidence, args = prepared
    current = preflight(*args)
    for key in ("trees", "visible", "runtime"):
        if current[key] != evidence[key]:
            raise ValueError(f"preflight changed: {key}")
    return _launch(args[0], args[1], job.model, job.effort, timeout)


def grade(prepared, run_dir, cases, timeout=120):
    """Recheck grader identity and use an offline copy of the completed workspace."""
    job = prepared[0]
    checks = Path(run_dir) / "checks" / job.case
    if digest(canonical(tree(checks))) != cases[job.case]["grader_sha256"]:
        return "invalid"
    with tempfile.TemporaryDirectory() as tmp:
        work = shutil.copytree(job.work, Path(tmp) / "work", symlinks=True)
        prefix = sandbox(work, checks=checks, mounts=job.mounts)
        return _grade(prefix, job.case, timeout)
