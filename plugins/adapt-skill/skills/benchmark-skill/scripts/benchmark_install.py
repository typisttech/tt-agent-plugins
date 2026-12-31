"""Prepare private, read-only installations for a benchmark run."""

import json
import re
import stat
import shutil
import tempfile
from pathlib import Path

from benchmark_tree import tree


_HOME = Path("/home")
_PROFILE = _HOME / ".codex"
_CACHE = _PROFILE / "plugins/cache"
_MANIFESTS = ("plugin.json", ".codex-plugin/plugin.json")
_MARKET = "benchmark"
_BUNDLED = "[skills.bundled]\nenabled = false\n"


def _plugin_name(source):
    names = set()
    for path in (source / name for name in _MANIFESTS):
        if path.is_file():
            name = json.loads(path.read_bytes()).get("name")
            if not isinstance(name, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]*", name):
                raise ValueError(f"invalid plugin name in {path}")
            names.add(name)
    if len(names) > 1:
        raise ValueError(f"conflicting plugin names in {source}")
    return next(iter(names), None)


def _install_plugins(root, market, packages):
    from benchmark import run, sandbox

    installed = {}
    with tempfile.TemporaryDirectory(prefix=".installer-") as directory:
        home, work = Path(directory) / "home", Path(directory) / "work"
        config = home / _PROFILE.relative_to(_HOME) / "config.toml"
        config.parent.mkdir(parents=True)
        config.write_text(_BUNDLED, encoding="utf-8")
        work.mkdir()
        prefix = sandbox(work, home=home, mounts=((market, "/market"),))
        prefix.remove("--share-net")
        run(prefix, "codex", "plugin", "marketplace", "add", "/market")
        for name in sorted(packages):
            identity = f"{name}@{_MARKET}"
            result = json.loads(run(prefix, "codex", "plugin", "add", identity, "--json"))
            path = Path(result["installedPath"])
            if result.get("pluginId") != identity or path.parent != _CACHE / _MARKET / name:
                raise ValueError(f"unexpected installation result for {identity}: {path}")
            installed[name] = path
        for name, path in installed.items():
            installed_source = home / path.relative_to(_HOME)
            if installed_source.resolve() != installed_source or tree(installed_source) != packages[name]:
                raise ValueError(f"installed package differs from staged package: {name}@{_MARKET}")
            target = root / "cache" / path.relative_to(_CACHE)
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copytree(installed_source, target)
            if tree(target) != packages[name]:
                raise ValueError("archived installation differs from installed package")
    return installed


def _mount_fingerprint(mounts):
    from benchmark import canonical, digest

    pending = []
    for source, destination in mounts:
        source = Path(source)
        if source.resolve(strict=True) != source:
            raise ValueError(f"aliased mount source for {destination}")
        pending.append((source, Path(destination)))

    entries = {}
    while pending:
        source, destination = pending.pop()
        info = source.lstat()
        if stat.S_ISDIR(info.st_mode):
            pending.extend((child, destination / child.name) for child in source.iterdir())
        elif not stat.S_ISREG(info.st_mode):
            raise ValueError(f"invalid mounted entry at {destination}")
        entries[str(destination)] = (
            info.st_dev, info.st_ino, info.st_ctime_ns, info.st_mode, info.st_size,
        )
    return digest(canonical(entries))


def check_snapshot(mounts, evidence):
    """Detect host edits to the prepared mount sources before launching an attempt."""
    try:
        current = _mount_fingerprint(mounts)
    except (OSError, RuntimeError, ValueError) as error:
        raise ValueError("prepared installation changed since validation") from error
    if current != evidence.get("mount_sha256"):
        raise ValueError("prepared installation changed since validation")


def _grading_identities(inputs):
    pending = list(map(Path, inputs))
    protected = set()
    while pending:
        path = pending.pop()
        try:
            info = path.lstat()
        except FileNotFoundError:
            # An archived case may outlive its original checks directory.
            continue
        identity = (info.st_dev, info.st_ino)
        if identity not in protected and stat.S_ISDIR(info.st_mode):
            pending.extend(path.iterdir())
        protected.add(identity)
    return protected


def install(root: Path, sources: tuple[Path, ...], validate, *, grading_inputs=()):
    """Stage reviewed sources, validate them together, and return mount and source evidence."""
    from benchmark import _evaluation_path, canonical, digest, stage_package

    root = Path(root).resolve()
    root.mkdir(parents=True)
    market = root / "marketplace"
    staged = {}
    packages = {}
    mounts = []
    protected = _grading_identities(grading_inputs) if sources else set()

    def reject_grading_input(path):
        info = path.lstat()
        if (info.st_dev, info.st_ino) in protected:
            raise ValueError(f"installation source exposes grading material: {path}")

    check = reject_grading_input if protected else None
    for original in map(Path, sources):
        source = original.resolve(strict=True)
        if original.is_symlink() or (
            root.is_relative_to(source) and not _evaluation_path(source, root.relative_to(source))
        ):
            raise ValueError(f"invalid installation source: {original}")
        if check is not None:
            check(source)
        plugin = _plugin_name(source)
        if plugin is not None:
            destination = market / "plugins" / plugin
        elif source.name != ".system" and (source / "SKILL.md").is_file():
            destination = root / "skills" / source.name
        else:
            raise ValueError(f"expected a standalone skill or plugin: {source}")
        if destination.exists():
            raise ValueError(f"duplicate source in installation: {source}")
        stage_package(source, destination, check=check)
        files = tree(destination)
        staged[destination] = (source, plugin, files)
        if plugin is not None:
            packages[plugin] = files

    checks = {}
    if staged:
        if not callable(validate):
            raise ValueError("provide static validation for nonempty installations")
        catalog = market / ".agents/plugins/marketplace.json"
        catalog_text = ""
        required = {"skills", "resources"}
        if packages:
            catalog.parent.mkdir(parents=True)
            plugins = [
                {"name": name, "source": {"source": "local", "path": f"./plugins/{name}"}}
                for name in sorted(packages)
            ]
            catalog_text = json.dumps({"name": _MARKET, "plugins": plugins})
            catalog.write_text(catalog_text, encoding="utf-8")
            required.add("package")
        checks = validate(tuple(staged))
        if (
            not isinstance(checks, dict)
            or not required.issubset(checks)
            or any(verdict != "pass" for verdict in checks.values())
        ):
            raise ValueError("static installation validation missing or unsuccessful")
        if any(tree(path) != files for path, (_, _, files) in staged.items()):
            raise ValueError("staged source changed during validation")
        if packages and (catalog.resolve() != catalog or catalog.read_text() != catalog_text):
            raise ValueError("staged marketplace changed during validation")

    installed = _install_plugins(root, market, packages) if packages else {}
    if installed:
        mounts.append((root / "cache", str(_CACHE)))
    config = root / "config.toml"
    config_text = _BUNDLED + "".join(
        f'\n[plugins."{name}@{_MARKET}"]\nenabled = true\n' for name in installed
    )
    config.write_text(config_text, encoding="utf-8")
    mounts.append((config, str(_PROFILE / "config.toml")))

    identities = []
    skill_hashes = set()
    for destination, (source, plugin, files) in staged.items():
        path = str(installed[plugin] if plugin is not None else _PROFILE / "skills" / source.name)
        if plugin is None:
            mounts.append((destination, path))
        identities.append({"source": str(source), "installed": path, "sha256": digest(canonical(files))})
        skill_hashes.update(
            content for name, (content, _) in files.items()
            if content is not None and Path(name).name == "SKILL.md"
        )
    identities.sort(key=lambda entry: entry["installed"])
    identities_by_path = {entry["installed"]: entry["sha256"] for entry in identities}
    return tuple(mounts), {
        "sha256": digest(canonical([config_text, stat.S_IMODE(config.stat().st_mode), identities_by_path])),
        "mount_sha256": _mount_fingerprint(mounts),
        "sources": identities,
        "checks": checks.copy(),
        "skill_hashes": sorted(skill_hashes),
    }
