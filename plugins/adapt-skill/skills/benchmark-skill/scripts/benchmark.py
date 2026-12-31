"""Prepare shared benchmark inputs and run isolated outcome evaluations."""

import hashlib
import json
import os
import platform
import re
import shutil
import stat
import subprocess
import tempfile
from copy import deepcopy
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4

from benchmark_driver import Job, jobs
from benchmark_grading import combine, grading_rules
from benchmark_tree import tree


_CODEX_HOME = Path("/home/.codex")
_CONFIG = _CODEX_HOME / "config.toml"
_RUNTIME = ("codex", "codex-code-mode-host", "codex-exec-server")
_PLUGIN_MANIFESTS = ("plugin.json", ".codex-plugin/plugin.json")


def utc():
    return datetime.now(UTC).isoformat()


def digest(data):
    return hashlib.sha256(data).hexdigest()


def canonical(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode(
        "utf-8", errors="backslashreplace",
    )


def _evaluation_path(source, relative):
    if "evals" in relative.parts:
        return True
    # Other plugins and sibling skills may execute their tests at runtime.
    if source.name == "benchmark-skill" and relative == Path("tests"):
        return (source / "SKILL.md").is_file()
    if relative != Path("skills/benchmark-skill/tests"):
        return False
    return any(
        (source / manifest).is_file()
        and json.loads((source / manifest).read_bytes()).get("name") == "adapt-skill"
        for manifest in _PLUGIN_MANIFESTS
    )


def stage_package(source, destination, *, check=None):
    """Copy a reviewed plugin into a fresh marketplace without its evaluation data."""

    source = Path(source)
    if source.is_symlink():
        raise ValueError(source)

    def exclude(folder, names):
        omitted = {".git", ".ruff_cache", ".pytest_cache", "__pycache__"}
        for name in set(names) - omitted:
            path = Path(folder) / name
            if _evaluation_path(source, path.relative_to(source)):
                omitted.add(name)
            elif path.is_symlink():
                raise ValueError(path)
            elif check is not None:
                check(path)
        return omitted

    return shutil.copytree(source, destination, ignore=exclude)


def _case_digest(case):
    return digest(canonical({k: v for k, v in case.items() if k not in {"input_sha256", "checks_source"}}))


def attempt_digest(record):
    return digest(canonical({key: value for key, value in record.items() if key != "attempt_sha256"}))


def _check_prompt(prompt):
    if not isinstance(prompt, str) or not prompt.strip():
        raise ValueError("prompt must be nonempty text")


def freeze(run, case, prompt, criteria, fixture, grading, checks=None):
    """Snapshot one case. Use a dedicated checks directory for its full dependency set."""
    _check_prompt(prompt)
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
        "criteria": criteria,
        "fixture_sha256": digest(data),
        "grader_sha256": digest(canonical(tree(dest))),
    }
    if checks is not None:
        fields["checks_source"] = str(Path(checks).resolve(strict=True))
    return dict(fields, input_sha256=_case_digest(fields))


def materialize(fixture, work):
    """Create a new Git workspace with a clean base and optional unstaged edits."""
    return _materialize(json.loads(Path(fixture).read_bytes()), work)


def _materialize(spec, work, *, skill_hashes=()):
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
            if any(
                (parent.name == ".agents" and child == "skills")
                or (parent.name == ".codex" and (child.endswith(".toml")
                    or child in {"skills", "rules", "plugins"}))
                for parent, child in zip(path.parents, reversed(path.parts))
            ):
                raise ValueError(f"fixture exposes Codex configuration or skills: {name}")
            if path.name.upper() == "SKILL.MD" and body is not None and name not in inputs:
                raise ValueError(f"declare {name} as a skill input")
            target = work / path
            target.parent.mkdir(parents=True, exist_ok=True)
            if body is None:
                target.unlink()
            else:
                data = body.encode()
                if skill_hashes and digest(data) in skill_hashes:
                    raise ValueError(f"fixture must be independent of installed skills: {name}")
                target.write_bytes(data)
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
                "GIT_AUTHOR_DATE": "2000-01-01T00:00:00Z",
                "GIT_COMMITTER_DATE": "2000-01-01T00:00:00Z",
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
    probes: tuple = ()
    mounts: tuple = ()


@dataclass
class Plan:
    run_dir: Path
    cases: dict
    variants: dict
    pairs: tuple
    repetitions: dict = field(default_factory=dict)
    environments: dict = field(default_factory=dict)
    controls: dict = field(default_factory=dict)
    validate: object = None
    manual: object = None
    timeout: int = 900

    @property
    def jobs(self):
        return jobs(self)


def _configure_environment(prefix, env):
    for name, value in env.variables.items():
        if not re.fullmatch("[A-Za-z_][A-Za-z_0-9]*", name) or name in {
            "HOME", "CODEX_HOME", "PATH", "LD_PRELOAD", "LD_LIBRARY_PATH", "BASH_ENV", "ENV",
            "XDG_CONFIG_HOME", "XDG_DATA_HOME", "XDG_CACHE_HOME", "XDG_STATE_HOME", "TMPDIR",
        }:
            raise ValueError(f"reserved or invalid environment variable: {name}")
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


def _overlap(left, right):
    return left.is_relative_to(right) or right.is_relative_to(left)


def _mount_source(source):
    path = Path(source).absolute()
    if path.resolve(strict=True) != path:
        raise ValueError(f"read-only mount source redirected: {path}")
    return path


def _check_dependency_files(source, destination):
    # Every link must be accounted for inside this mount. An extra link could
    # reach the archive or a private path without sharing its directory name.
    links = {}
    pending = [(source, None)]
    while pending:
        path, parent = pending.pop()
        info = path.lstat()
        identity = info.st_dev, info.st_ino
        if stat.S_ISDIR(info.st_mode):
            pending.extend((child, identity) for child in path.iterdir())
        elif stat.S_ISREG(info.st_mode):
            if info.st_nlink <= 1:
                continue
            names, count = links.setdefault(identity, (set(), info.st_nlink))
            names.add((parent, path.name))
            if info.st_nlink != count:
                raise ValueError(f"dependency mount at {destination} changed while checking hard links")
        elif not stat.S_ISLNK(info.st_mode):
            raise ValueError(f"dependency mount at {destination} contains a special file: {path}")
    if any(len(names) != count for names, count in links.values()):
        raise ValueError(f"dependency mount at {destination} contains a hard link outside its source")


def _mounts(mounts, work, home, env):
    dependencies = tuple(env.mounts)
    if any(not Path(dest).is_relative_to("/deps") for _, dest in dependencies):
        raise ValueError("mount runtime dependencies under /deps")
    seen = set()
    for source, destination in (*dependencies, *mounts):
        source = _mount_source(source)
        dest = Path(destination)
        install = (
            dest == _CONFIG
            or len(dest.parts) == 5 and dest.parent == _CODEX_HOME / "skills"
            or dest == _CODEX_HOME / "plugins/cache"
        )
        if (
            ".." in dest.parts or str(dest) != str(destination)
            or not (dest.is_relative_to("/deps") or home and (install or dest == Path("/market")))
            or any(_overlap(dest, previous) for previous in seen)
            or _overlap(source, work) or home and _overlap(source, home)
        ):
            raise ValueError(f"invalid read-only mount: {destination}")
        if dest.is_relative_to("/deps"):
            _check_dependency_files(source, dest)
        seen.add(dest)
        yield str(source), str(dest)


def _runtime_binaries():
    codex = shutil.which("codex")
    if not codex:
        raise ValueError("standalone Codex is unavailable")
    runtime = Path(codex).resolve().parent
    binaries = tuple((runtime / name).resolve() for name in _RUNTIME)
    for name, binary in zip(_RUNTIME, binaries, strict=True):
        if not binary.is_file() or not os.access(binary, os.X_OK):
            raise ValueError(f"standalone runtime executable is unavailable: {name} at {binary}")
    return binaries


def _runtime_identity(binaries):
    identities = []
    for binary in binaries:
        info = binary.stat()
        identities.append((binary, info.st_dev, info.st_ino, info.st_ctime_ns, info.st_size))
    return tuple(identities)


def sandbox(work, *, home=None, checks=None, mounts=(), environment=None, _runtime=None):
    """Build an isolated Linux command. Only an inference home enables networking."""
    work = Path(work).resolve(strict=True)
    env = environment or Environment()
    prefix = [
        "bwrap", "--die-with-parent", "--unshare-all", "--clearenv",
        "--ro-bind", "/usr", "/usr",
        "--symlink", "usr/bin", "/bin",
        "--symlink", "usr/lib", "/lib",
        "--proc", "/proc", "--dev", "/dev", "--tmpfs", "/tmp",
        "--bind", str(work), "/work", "--chdir", "/work",
        "--setenv", "HOME", "/home",
    ]
    if Path("/lib64").exists():
        prefix += ["--symlink", "usr/lib64", "/lib64"]
    if home is not None:
        if checks is not None:
            raise ValueError("grading requires a separate sandbox")
        home = Path(home).resolve()
        if _overlap(home, work):
            raise ValueError("use separate home and workspace directories")
        (home / ".codex").mkdir(parents=True, exist_ok=True)
        prefix += [
            "--share-net", "--bind", str(home), "/home",
            "--setenv", "CODEX_HOME", str(_CODEX_HOME),
        ]
        for name, binary in zip(_RUNTIME, _runtime or _runtime_binaries(), strict=True):
            prefix += ["--ro-bind", str(binary), "/runtime/" + name]
        for name in ("resolv.conf", "hosts", "ssl/certs"):
            path = "/etc/" + name
            if Path(path).exists():
                prefix += ["--ro-bind", path, path]
    else:
        prefix += ["--dir", "/home"]
        if checks is not None:
            prefix += ["--ro-bind", str(Path(checks).resolve(strict=True)), "/checks"]
    for source, dest in _mounts(mounts, work, home, env):
        prefix += ["--ro-bind", source, dest]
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


def _error(exc):
    if isinstance(exc, subprocess.CalledProcessError):
        return f"command exited {exc.returncode}"
    if isinstance(exc, subprocess.TimeoutExpired):
        return f"command timed out after {exc.timeout} seconds"
    return str(exc) or type(exc).__name__


def _grade(prefix, case, timeout=120, script="verify", response=None):
    """Only a successful, explicit, case-bound verdict counts."""
    try:
        result = json.loads(
            run(prefix, "/checks/" + script, case, timeout=timeout, stdin_text=response or "")
        )
    except (OSError, subprocess.SubprocessError, ValueError) as exc:
        return {"verdict": "unverified", "evidence": _error(exc)}
    for outcome in ("pass", "fail"):
        if result == {"case": case, "outcome": outcome}:
            return {"verdict": outcome, "evidence": result}
    return {"verdict": "unverified", "evidence": "missing explicit case-bound verdict"}


def check_grader(case, checks, controls, mounts=(), environment=None, script="verify"):
    """Exercise the grader on disposable fixtures, including an unknown ID."""
    if "pass" not in controls or set(controls) - {"pass", "fail"}:
        raise ValueError("provide a passing control and optional failing control")
    for outcome, fixture in [("unknown", controls["pass"]), *controls.items()]:
        spec = json.loads(Path(fixture).read_bytes())
        response = spec.pop("final_response", "")
        if not isinstance(response, str):
            raise ValueError("control final_response must be text")
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp) / "work"
            _materialize(spec, work)
            prefix = sandbox(work, checks=checks, mounts=mounts, environment=environment)
            if outcome == "unknown":
                try:
                    run(prefix, "/checks/" + script, "unknown-" + case, stdin_text=response)
                except subprocess.CalledProcessError as error:
                    if error.returncode == 2:
                        continue
                raise ValueError(f"{case} {script}: unknown IDs must exit 2")
            actual = _grade(prefix, case, script=script, response=response)
            if actual["verdict"] != outcome:
                raise ValueError(f"{case} {script} control expected {outcome}, got {actual}")
    return dict.fromkeys(("unknown", *controls), "pass")


def _check_runtime(prefix, mounts, hidden):
    _check_isolation(prefix, mounts, hidden)
    for tool in _RUNTIME[1:]:
        run(prefix, "/runtime/" + tool, "--help")
    help_text = run(prefix, "codex", "exec", "--help")
    if any(flag not in help_text for flag in ("--json", "--effort", "--model", "--sandbox")):
        raise ValueError("Codex exec lacks the required benchmark options")
    return {
        "codex": run(prefix, "codex", "--version").strip(),
        "git": run(prefix, "git", "--version").strip(),
    }


def _check_isolation(prefix, mounts, hidden):
    run(
        prefix, "python3", "-I", "-", json.dumps([str(dest) for _, dest in mounts]),
        *map(str, hidden),
        stdin_text=r"""
import json
import os
import sys
import tempfile
from pathlib import Path

for path in ["/checks", *sys.argv[2:]]:
    if os.path.lexists(path):
        raise ValueError(f"unexpected access at {path}")
for path in map(Path, json.loads(sys.argv[1])):
    if path.resolve(strict=True) != path or not os.statvfs(path).f_flag & os.ST_RDONLY:
        raise ValueError(f"installation mount is writable or aliased: {path}")
for path in ["/work", "/home/.codex", "/tmp"]:
    with tempfile.TemporaryFile(dir=path) as file:
        file.write(b"benchmark")
""",
    )


def _commands(prefix, commands):
    results = []
    for command in commands:
        if not command or isinstance(command, str):
            raise ValueError("supply runtime command argument lists")
        results.append(run(prefix, *command).strip())
    return results


def _command_identities(prefix, commands):
    names = sorted({command[0] for command in commands if command and not isinstance(command, str)})
    if not names:
        return []
    try:
        return run(prefix, "python3", "-I", "-c", """
import hashlib
import shutil
import sys

for name in sys.argv[1:]:
    path = shutil.which(name)
    if path is None:
        sys.exit(1)
    with open(path, "rb") as binary:
        print(hashlib.file_digest(binary, "sha256").hexdigest(), path)
""", *names).splitlines()
    except (OSError, subprocess.SubprocessError):
        return None


def _launch(prefix, prompt, model, effort, timeout=900):
    """Capture the public CLI completion, final agent message and available metadata."""
    error = None
    try:
        raw = run(
            prefix, "codex", "exec", "--json", "--model", model, "--effort", effort,
            "--sandbox", "workspace-write", "-", timeout=timeout, stdin_text=prompt,
        )
    except (subprocess.CalledProcessError, subprocess.TimeoutExpired) as exc:
        error = _error(exc)
        raw = exc.stdout or ""
        if isinstance(raw, bytes):
            raw = raw.decode("utf-8", errors="replace")

    result = {"status": "invalid", "usage": None, "final_response": None}
    kinds = []
    response = None
    for line in filter(str.strip, raw.split("\n")):
        try:
            event = json.loads(line)
        except ValueError:
            error = error or "invalid Codex JSONL event"
            continue
        if not isinstance(event, dict) or not isinstance(event.get("type"), str):
            error = error or "invalid Codex JSONL event"
            continue
        kind = event["type"]
        kinds.append(kind)
        if kind == "thread.started":
            session = event.get("thread_id")
            if not isinstance(session, str) or not session:
                error = error or "Codex did not report a thread ID"
            else:
                result.setdefault("session", session)
        if kind == "item.completed":
            item = event.get("item")
            if not isinstance(item, dict) or not isinstance(item.get("type"), str):
                error = error or "invalid completed Codex item"
            elif item.get("type") == "agent_message" and item.get("phase") != "commentary":
                if isinstance(item.get("text"), str):
                    response = item["text"]
                else:
                    error = error or "Codex reported an invalid agent message"
        if kind in {"turn.completed", "turn.failed", "error"} and isinstance(event.get("usage"), dict):
            result["usage"] = event["usage"]
        if kind in {"thread.started", "turn.started", "turn.completed", "turn.failed", "error"}:
            for key, requested, names in (
                ("actual_model", model, ("model",)),
                ("actual_effort", effort, ("reasoning_effort", "effort")),
            ):
                for name in names:
                    value = event.get(name)
                    if isinstance(value, str):
                        result[key] = value
                    if value is not None and value != requested:
                        error = error or f"Codex reported a different {name}"
    if (
        not kinds or kinds[0] != "thread.started" or kinds.count("thread.started") != 1
        or kinds[-1] != "turn.completed" or kinds.count("turn.completed") != 1
        or {"turn.failed", "error"}.intersection(kinds)
    ):
        error = error or "Codex did not complete one turn"
    if error:
        result["error"] = error
    else:
        result.update(status="completed", final_response=response)
    return result


def _case_files(run_dir, case_id, case):
    _check_prompt(case.get("prompt"))
    if _case_digest(case) != case["input_sha256"]:
        raise ValueError(f"{case_id} changed after freezing")
    fixture = run_dir / "fixtures" / (case_id + ".json")
    checks = run_dir / "checks" / case_id
    if digest(fixture.read_bytes()) != case["fixture_sha256"]:
        raise ValueError(f"{case_id} fixture changed")
    if digest(canonical(tree(checks))) != case["grader_sha256"]:
        raise ValueError(f"{case_id} grader changed")
    return fixture, checks


def _host_skill_paths():
    home = Path.home()
    default = home / ".codex"
    return {
        default.resolve(),
        Path(os.environ.get("CODEX_HOME", default)).resolve(),
        (home / ".agents/skills").resolve(),
    }


def _check_dependencies(env, protected):
    hidden = protected | _host_skill_paths()
    host_home = Path.home().resolve()
    for source, dest in env.mounts:
        root = _mount_source(source)
        if any(_overlap(root, path) for path in hidden) or host_home.is_relative_to(root):
            raise ValueError(f"dependency mount exposes benchmark, grading, skill, or profile files at {dest}")


def _environment_evidence(env):
    return {
        "variables": sorted(env.variables),
        "paths": env.paths,
        "writable": env.writable,
        "limits": env.limits,
        "mounts": [(str(source), dest) for source, dest in env.mounts],
    }


def _dependency_digest(env):
    try:
        mounts = {}
        for source, dest in env.mounts:
            source = _mount_source(source)
            _check_dependency_files(source, dest)
            mounts[dest] = [source.stat().st_mode & 0o777,
                            tree(source, modes=0o777) if source.is_dir() else digest(source.read_bytes())]
    except (OSError, ValueError):
        return None
    return digest(canonical(mounts))


def _check_dependency_digest(env, expected):
    if expected is not None and env.mounts and _dependency_digest(env) != expected:
        raise ValueError("dependency contents changed since preparation")


def _environment_digest(env, runtime, capabilities, dependencies):
    # Avoid recording values or hashes of potentially secret environment overrides.
    if dependencies is None or env.variables or runtime["probe_binaries"] is None or any(
        binaries is None for binaries, _ in capabilities.values()
    ):
        return None
    try:
        os_release = platform.freedesktop_os_release()
    except (OSError, ValueError):
        return None
    return digest(canonical({
        "version": 3,
        "system": [platform.system(), platform.release(), platform.machine(), os_release],
        "runtime": runtime,
        "dependencies": dependencies,
        "paths": env.paths,
        "writable": env.writable,
        "limits": env.limits,
        "capabilities": env.capabilities,
        "capability_evidence": capabilities,
        "probes": env.probes,
    }))


def _control_paths(controls, grading_inputs):
    if isinstance(controls, dict):
        return {key: _control_paths(value, grading_inputs) for key, value in controls.items()}
    path = Path(controls).resolve(strict=True)
    grading_inputs.add(path)
    return path


def _case_controls(case_id, checks, grading, rules, fixtures, env):
    results = {}
    checked = {}
    for key, parts in rules.items():
        for part in parts:
            if part["kind"] == "executable":
                script = part.get("script", "verify")
                selected = fixtures if grading["kind"] == "executable" else fixtures.get(key, {})
                identity = script, tuple(
                    (name, digest(Path(path).read_bytes())) for name, path in sorted(selected.items())
                )
                if identity not in checked:
                    checked[identity] = check_grader(
                        case_id, checks, selected, environment=env, script=script,
                    )
                results[key] = checked[identity]
    return results


def _check_cases(protected, cases, files, environments, controls, variants):
    rules, evidence, runtime, checked = {}, {}, {}, set()
    binaries = _runtime_binaries()
    runtime_identity = _runtime_identity(binaries)
    runtime_hashes = None
    host_paths = {Path.home().resolve(), *_host_skill_paths()} - {Path("/"), Path("/home"), _CODEX_HOME}
    hidden = sorted(protected | host_paths)
    skill_hashes = {sha for _, installation in variants.values() for sha in installation["skill_hashes"]}
    first_mounts, first_installation = next(iter(variants.values()))
    for case_id, case in cases.items():
        fixture, checks = files[case_id]
        grading = json.loads((checks / "grading.json").read_bytes())
        rules[case_id] = grading_rules(case["criteria"], grading, checks)
        env = environments.get(case_id, Environment())
        _check_dependencies(env, protected)
        dependencies = _dependency_digest(env)
        facts = _environment_evidence(env)
        env_key = canonical({**facts, "variables": {k: str(v) for k, v in env.variables.items()}})
        with tempfile.TemporaryDirectory() as tmp:
            work, home = Path(tmp) / "work", Path(tmp) / "home"
            _materialize(json.loads(fixture.read_bytes()), work, skill_hashes=skill_hashes)
            prefix = sandbox(work, home=home, mounts=first_mounts, environment=env, _runtime=binaries)
            if env_key not in runtime:
                info = _check_runtime(prefix, first_mounts, hidden)
                if runtime_hashes is None:
                    runtime_hashes = run(prefix, "sha256sum", *["/runtime/" + tool for tool in _RUNTIME])
                info["runtime"] = runtime_hashes.splitlines()
                runtime[env_key] = info
                checked.add(first_installation["sha256"])
            for mounts, installation in variants.values():
                if installation["sha256"] not in checked:
                    other = sandbox(work, home=home, mounts=mounts, environment=env, _runtime=binaries)
                    _check_isolation(other, mounts, hidden)
                    checked.add(installation["sha256"])
            probe_binaries = _command_identities(prefix, env.probes)
            probe_outputs = _commands(prefix, env.probes)
            for value in filter(None, map(str, env.variables.values())):
                probe_outputs = [output.replace(value, "[redacted]") for output in probe_outputs]
        case_runtime = {**runtime[env_key], "probe_binaries": probe_binaries, "probes": probe_outputs}
        capability_evidence = {}
        for name, command in env.capabilities.items():
            if not name:
                raise ValueError("supply capability names")
            with tempfile.TemporaryDirectory() as tmp:
                work, home = Path(tmp) / "work", Path(tmp) / "home"
                materialize(fixture, work)
                prefix = sandbox(work, home=home, mounts=first_mounts, environment=env, _runtime=binaries)
                binaries_for_command = _command_identities(prefix, (command,))
                output, = _commands(prefix, (command,))
                capability_evidence[name] = (binaries_for_command, digest(output.encode()))
        evidence[case_id] = {
            **facts, **case_runtime, "capabilities": dict.fromkeys(env.capabilities, "pass"),
            "dependency_sha256": dependencies,
            "reuse_sha256": _environment_digest(env, case_runtime, capability_evidence, dependencies),
            "controls": _case_controls(case_id, checks, grading, rules[case_id],
                                       controls.get(case_id, {}), env),
        }
    return rules, evidence, runtime_identity


def _write_new_json(path, value):
    data = canonical(value)
    with path.open("xb") as output:
        output.write(data + b"\n")


def _variant_sources(items):
    originals = tuple(map(Path, items))
    for source in originals:
        if source.is_symlink():
            raise ValueError(f"variant source root is a symlink: {source}")
    sources = tuple(sorted(source.resolve(strict=True) for source in originals))
    if len(set(sources)) != len(sources):
        raise ValueError("duplicate source paths in one installation")
    return sources


def _command_arguments(command):
    if not command or isinstance(command, (str, bytes, os.PathLike)):
        raise ValueError("supply runtime command argument lists")
    return tuple(map(os.fsdecode, command))


def prepare(plan):
    """Freeze the plan's bindings and satisfy shared prerequisites before inference."""
    from benchmark_install import install

    planned_jobs = tuple(plan.jobs)
    run_dir = Path(plan.run_dir).resolve(strict=True)
    cases = deepcopy(plan.cases)
    environments = deepcopy(plan.environments)
    if (environments.keys() | plan.controls.keys()) - cases.keys():
        raise ValueError("environments and controls must refer to planned cases")
    source_sets = {name: _variant_sources(items) for name, items in plan.variants.items()}
    protected = {run_dir, *(source for sources in source_sets.values() for source in sources)}
    grading_inputs = set()
    for case in cases.values():
        checks_source = case.pop("checks_source", None)
        if checks_source is not None:
            grading_inputs.add(Path(checks_source).resolve())
    controls = _control_paths(plan.controls, grading_inputs)
    protected.update(grading_inputs)
    for env in environments.values():
        env.capabilities = {name: _command_arguments(command) for name, command in env.capabilities.items()}
        env.probes = tuple(map(_command_arguments, env.probes))
        env.mounts = tuple((Path(source).resolve(strict=True), str(dest)) for source, dest in env.mounts)
        _check_dependencies(env, protected)
    if run_dir.is_relative_to("/usr"):
        raise ValueError("keep the benchmark archive outside sandbox system paths")
    files = {key: _case_files(run_dir, key, case) for key, case in cases.items()}
    grading_inputs.update(checks for _, checks in files.values())
    prepared_root = run_dir / "installations"
    prepared_root.mkdir()
    installations = {}
    source_hashes = {}
    variants = {}
    for name, sources in source_sets.items():
        if sources not in installations:
            installations[sources] = install(
                prepared_root / str(len(installations)), sources, plan.validate,
                grading_inputs=grading_inputs,
            )
            _, installation = installations[sources]
            for entry in installation["sources"]:
                source, sha = entry["source"], entry["sha256"]
                if source_hashes.setdefault(source, sha) != sha:
                    raise ValueError(f"installation source changed between variant preparations: {source}")
        variants[name] = installations[sources]
    rules, evidence, runtime_identity = _check_cases(
        protected, cases, files, environments, controls, variants,
    )
    (run_dir / "attempts").mkdir()
    (run_dir / "attempts.txt").touch(exist_ok=False)
    manifest = {
        "run_id": uuid4().hex,
        "prepared": utc(),
        "pairs": list(plan.pairs),
        "repetitions": dict(plan.repetitions),
        "timeout": plan.timeout,
        "cases": cases,
        "variants": {name: installation for name, (_, installation) in variants.items()},
        "environments": evidence,
    }
    _write_new_json(run_dir / "environment.json", manifest)
    return _Benchmark(
        planned_jobs, run_dir, cases, variants, frozenset(planned_jobs), rules, environments,
        frozenset(protected), runtime_identity,
        manifest, plan.manual, plan.timeout,
    )


def _prepare_workspace_links(work):
    links = [path for path in work.rglob("*") if path.is_symlink()]
    for link in links:
        raw_target = os.readlink(link)
        target = Path(raw_target)
        if target.is_absolute():
            if not target.is_relative_to("/work"):
                raise ValueError("workspace contains an escaping symlink")
            relative_root = Path(os.path.relpath(work, link.parent))
            relative = str(relative_root / target.relative_to("/work"))
            if raw_target.endswith(("/", "/.")):
                relative += "/"
            link.unlink()
            link.symlink_to(relative)
    for link in links:
        target = Path(os.readlink(link))
        # Check intermediate hops as well as the final target.
        for prefix in (target, *target.parents):
            if not (link.parent / prefix).resolve().is_relative_to(work):
                raise ValueError("workspace contains an escaping symlink")


@dataclass(frozen=True)
class _Benchmark:
    jobs: tuple[Job, ...]
    _run_dir: Path
    _cases: dict
    _variants: dict
    _jobs: frozenset
    _rules: dict
    _environments: dict
    _protected: frozenset
    _runtime_identity: tuple
    _manifest: dict
    _manual: object
    _timeout: int

    @property
    def rules(self):
        return deepcopy(self._rules)

    @property
    def run_dir(self):
        return self._run_dir

    @property
    def manifest(self):
        return deepcopy(self._manifest)

    def check_runtime_inputs(self, job):
        from benchmark_install import check_snapshot

        environment = self._environments.get(job.case, Environment())
        _check_dependencies(environment, self._protected)
        _check_dependency_digest(environment, self._manifest["environments"][job.case]["dependency_sha256"])
        check_snapshot(*self._variants[job.variant])
        binaries = _runtime_binaries()
        if _runtime_identity(binaries) != self._runtime_identity:
            raise ValueError("Codex runtime changed since preparation")
        return binaries

    def pruning_failures(self):
        from benchmark_results import fresh_pruning_failures

        return fresh_pruning_failures(self, self._rules)

    def run(self, job, *, inherited_failures=()):
        """Create, execute, grade and archive one fresh eligible attempt."""
        identity = Job(job.case, job.model, job.effort, job.variant, job.repetition)
        if identity not in self._jobs:
            raise ValueError("job is outside the prepared plan")
        rules = self._rules[job.case]
        active = tuple(rules) if job.active is None else tuple(job.active)
        if not active or len(set(active)) != len(active) or set(active) - rules.keys():
            raise ValueError("specify unique, eligible active criteria")
        case = self._cases[job.case]
        mounts, installation = self._variants[job.variant]
        environment = self._environments.get(job.case, Environment())
        environment_evidence = self._manifest["environments"][job.case]
        dependencies = environment_evidence["dependency_sha256"]
        result = {
            "attempt_id": uuid4().hex,
            "run_id": self._manifest["run_id"],
            "manifest_sha256": digest(canonical(self._manifest)),
            "timeout": self._timeout,
            "case": job.case,
            "variant": job.variant,
            "repetition": job.repetition,
            "requested_model": job.model,
            "requested_effort": job.effort,
            "input_sha256": case["input_sha256"],
            "variant_sha256": installation["sha256"],
            "mount_sha256": installation["mount_sha256"],
            "environment_sha256": environment_evidence["reuse_sha256"],
            "inherited_failures": sorted(inherited_failures),
            "status": "invalid",
            "start": utc(),
            "usage": None,
            "final_response": None,
            "components": {},
            "verdicts": {key: "unverified" if key in active else "skipped" for key in rules},
        }
        inventory_fd = os.open(
            self._run_dir / "attempts.txt", os.O_WRONLY | os.O_APPEND | os.O_NOFOLLOW | os.O_NONBLOCK,
        )
        with os.fdopen(inventory_fd, "wb", buffering=0) as inventory:
            if not stat.S_ISREG(os.fstat(inventory.fileno()).st_mode):
                raise ValueError("the attempt inventory must be a regular file")
            entry = (result["attempt_id"] + "\n").encode("ascii")
            if inventory.write(entry) != len(entry):
                raise OSError("could not register benchmark attempt")
        phase = "setup"
        try:
            with tempfile.TemporaryDirectory() as tmp:
                work, home = Path(tmp) / "work", Path(tmp) / "home"
                fixture, checks = _case_files(self._run_dir, job.case, case)
                materialize(fixture, work)
                binaries = self.check_runtime_inputs(job)
                prefix = sandbox(work, home=home, mounts=mounts, environment=environment, _runtime=binaries)
                phase = "execution"
                result.update(_launch(prefix, case["prompt"], job.model, job.effort, self._timeout))
                if result["status"] == "invalid":
                    result["phase"] = phase
                else:
                    phase = "grading"
                    _check_dependency_digest(environment, dependencies)
                    for key in active:
                        parts = {
                            part["kind"]: self._grade_part(
                                job.case, key, part, work, checks, case["grader_sha256"],
                                environment, result["final_response"],
                            )
                            for part in rules[key]
                        }
                        result["components"][key] = parts
                        result["verdicts"][key] = combine(
                            [part["verdict"] for part in parts.values()]
                        )
                    _check_dependency_digest(environment, dependencies)
        except (OSError, subprocess.SubprocessError, ValueError) as exc:
            result.update(status="invalid", phase=phase, error=_error(exc))
        if result["status"] == "invalid":
            result["verdicts"].update(dict.fromkeys(active, "unverified"))
        result["end"] = utc()
        result["attempt_sha256"] = attempt_digest(result)
        _write_new_json(self._run_dir / "attempts" / (result["attempt_id"] + ".json"), result)
        return result

    def _grade_part(self, case, key, part, work, checks, grader_sha256, env, response):
        executable = part["kind"] == "executable"
        if not executable and self._manual is None:
            return {"verdict": "unverified", "evidence": "manual evaluator unavailable"}
        try:
            with tempfile.TemporaryDirectory() as tmp:
                copy = shutil.copytree(work, Path(tmp) / "work", symlinks=True).resolve()
                _prepare_workspace_links(copy)
                if executable:
                    _check_dependencies(env, self._protected)
                    prefix = sandbox(copy, checks=checks, environment=env)
                    if digest(canonical(tree(checks))) != grader_sha256:
                        return {"verdict": "unverified", "evidence": "frozen grader changed during execution"}
                    return _grade(prefix, case, script=part.get("script", "verify"), response=response)
                verdict, reason = self._manual(key, deepcopy(part), copy, response)
        except Exception as exc:
            return {"verdict": "unverified", "evidence": _error(exc)}
        if not isinstance(reason, str) or not reason.strip():
            return {"verdict": "unverified", "evidence": ""}
        return {"verdict": verdict if verdict in ("pass", "fail") else "unverified", "evidence": reason}
