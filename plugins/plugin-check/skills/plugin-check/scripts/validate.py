#!/usr/bin/env python3
"""Check the local tt-agent-plugins catalog without loading its plugins."""

import argparse
import json
import re
import sys
from pathlib import Path, PurePosixPath


CATALOG = Path(".agents/plugins/marketplace.json")
NAME = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")


def nonempty(value):
    return isinstance(value, str) and bool(value.strip())


def valid_name(value):
    return nonempty(value) and len(value) <= 64 and NAME.fullmatch(value) is not None


def read_object(path):
    with path.open(encoding="utf-8") as file:
        data = json.load(file)
    if not isinstance(data, dict):
        raise ValueError("expected a JSON object")
    return data


class Validator:
    def __init__(self, root):
        self.root = root
        self.errors = []

    def error(self, path, message):
        self.errors.append(f"{path.relative_to(self.root)}: {message}")

    def object(self, path):
        try:
            return read_object(path)
        except (OSError, ValueError) as error:
            self.error(path, error)
            return None

    def local_path(self, owner, field, base, value, *, directory=False):
        if (
            not isinstance(value, str)
            or not value.startswith("./")
            or ".." in PurePosixPath(value).parts
            or "\\" in value
            or "\0" in value
        ):
            self.error(owner, f"{field} must be a local path starting with ./")
            return None
        path = base / value
        try:
            inside = path.resolve().is_relative_to(base.resolve())
            exists = path.is_dir() if directory else path.is_file()
        except (OSError, RuntimeError):
            inside = exists = False
        if not inside or not exists:
            kind = "directory" if directory else "file"
            location = base.relative_to(self.root)
            self.error(owner, f"{field} must point to an existing {kind} within {location}: {value}")
            return None
        return path

    def marketplace(self):
        path = self.root / CATALOG
        catalog = self.object(path)
        if catalog is None:
            return
        if catalog.get("name") != "tt-agent-plugins":
            self.error(path, "name must be tt-agent-plugins")
        interface = catalog.get("interface", {})
        if not isinstance(interface, dict):
            self.error(path, "interface must be an object")
        elif "displayName" in interface and not nonempty(interface["displayName"]):
            self.error(path, "interface.displayName must be a nonempty string")
        entries = catalog.get("plugins")
        if not isinstance(entries, list) or not entries:
            self.error(path, "plugins must be a nonempty array")
            return
        names = set()
        for index, entry in enumerate(entries):
            label = f"plugins[{index}]"
            if not isinstance(entry, dict) or not valid_name(entry.get("name")):
                self.error(path, f"{label}.name must be a lower-case hyphenated identifier")
                continue
            name = entry["name"]
            if name in names:
                self.error(path, f"duplicate plugin {name}")
                continue
            names.add(name)
            policy = entry.get("policy")
            if not isinstance(policy, dict):
                policy = {}
            if policy.get("installation") not in ("AVAILABLE", "NOT_AVAILABLE", "INSTALLED_BY_DEFAULT"):
                self.error(path, f"{label}.policy.installation is invalid")
            if policy.get("authentication") not in ("ON_INSTALL", "ON_USE"):
                self.error(path, f"{label}.policy.authentication is invalid")
            if not nonempty(entry.get("category")):
                self.error(path, f"{label}.category must be a nonempty string")
            source = entry.get("source")
            expected = f"./plugins/{name}"
            if not isinstance(source, dict) or source.get("source") != "local" or source.get("path") != expected:
                self.error(path, f"{label}.source must be local with path {expected}")
                continue
            plugin = self.local_path(path, f"{label}.source.path", self.root, expected, directory=True)
            if plugin and plugin.resolve().name == name:
                self.plugin(plugin)
            elif plugin:
                self.error(path, f"{label} resolves to a folder named {plugin.resolve().name}, expected {name}")

        for manifest in sorted((self.root / "plugins").glob("*/.codex-plugin/plugin.json")):
            if manifest.parent.parent.name not in names:
                self.error(manifest, "plugin is missing from the marketplace")

    def plugin(self, root):
        owner = root / ".codex-plugin/plugin.json"
        if not self.local_path(owner, "manifest", root, "./.codex-plugin/plugin.json"):
            return
        manifest = self.object(owner)
        if manifest is None:
            return
        if manifest.get("name") != root.name:
            self.error(owner, f"name must match plugin directory {root.name}")
        if not nonempty(manifest.get("version")):
            self.error(owner, "version must be a nonempty string")

        for field, default, check in (
            ("skills", "./skills/", self.skills),
            ("hooks", "./hooks.json", self.hooks),
        ):
            paths = set()
            if field in manifest:
                path = self.local_path(owner, field, root, manifest[field], directory=field == "skills")
                if path:
                    paths.add(path)
            default_path = root / default
            if default_path.exists() or default_path.is_symlink():
                if default_path not in paths:
                    path = self.local_path(owner, field, root, default, directory=field == "skills")
                    if path:
                        paths.add(path)
            for path in sorted(paths):
                check(path)
        for field in ("mcpServers", "apps"):
            if field in manifest:
                self.local_path(owner, field, root, manifest[field])
        interface = manifest.get("interface", {})
        if not isinstance(interface, dict):
            self.error(owner, "interface must be an object")
            return
        for field in ("composerIcon", "logo"):
            if field in interface:
                self.local_path(owner, f"interface.{field}", root, interface[field])
        screenshots = interface.get("screenshots", [])
        if not isinstance(screenshots, list):
            self.error(owner, "interface.screenshots must be an array")
            return
        for index, value in enumerate(screenshots):
            self.local_path(owner, f"interface.screenshots[{index}]", root, value)

    def skills(self, directory):
        paths = sorted(directory.glob("*/SKILL.md"))
        if not paths:
            self.error(directory, "expected at least one skill directory containing SKILL.md")
        for path in paths:
            if not self.local_path(directory, "skill", directory, f"./{path.relative_to(directory)}"):
                continue
            try:
                lines = path.read_text(encoding="utf-8").splitlines()
                end = lines.index("---", 1) if lines and lines[0] == "---" else 0
            except (OSError, ValueError):
                end = 0
            if not end:
                self.error(path, "expected --- delimited frontmatter")
                continue
            for field in ("name", "description"):
                values = [line.partition(":")[2].strip() for line in lines[1:end] if line.startswith(f"{field}:")]
                if len(values) != 1 or not values[0].strip("'\" \t|>"):
                    self.error(path, f"frontmatter needs one inline {field}")
                elif field == "name":
                    name = values[0].strip("'\"")
                    if not valid_name(name) or name != path.parent.name:
                        self.error(path, f"skill name must match its directory {path.parent.name}")

    def hooks(self, path):
        config = self.object(path)
        if config is None:
            return
        events = config.get("hooks")
        if not isinstance(events, dict) or not events:
            self.error(path, "hooks must be a nonempty object keyed by event")
            return
        for event, groups in events.items():
            if not nonempty(event) or not isinstance(groups, list) or not groups:
                self.error(path, f"hook event {event!r} needs a nonempty array of groups")
                continue
            for index, group in enumerate(groups):
                label = f"hooks.{event}[{index}]"
                if not isinstance(group, dict):
                    self.error(path, f"{label} must be an object")
                    continue
                if "matcher" in group and not isinstance(group["matcher"], str):
                    self.error(path, f"{label}.matcher must be a string")
                commands = group.get("hooks")
                if not isinstance(commands, list) or not commands:
                    self.error(path, f"{label}.hooks must be a nonempty array")
                    continue
                for number, command in enumerate(commands):
                    if not isinstance(command, dict) or command.get("type") != "command" or not nonempty(command.get("command")):
                        self.error(path, f"{label}.hooks[{number}] needs type command and a nonempty command")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", nargs="?", type=Path, default=Path.cwd(), help="marketplace worktree (default: current directory)")
    args = parser.parse_args()
    validator = Validator(args.root.resolve())
    validator.marketplace()
    if validator.errors:
        print("\n".join(validator.errors), file=sys.stderr)
        return 1
    print("tt-agent-plugins: validation passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
