import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest


VALIDATOR = (
    Path(__file__).resolve().parents[1]
    / "plugins/plugin-check/skills/plugin-check/scripts/validate.py"
)
CATALOG = ".agents/plugins/marketplace.json"
MANIFEST = "plugins/sample/.codex-plugin/plugin.json"
SKILL = "plugins/sample/skills/sample/SKILL.md"
HOOKS = "plugins/sample/hooks.json"


class PluginCheckTest(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.entry = {
            "name": "sample",
            "source": {"source": "local", "path": "./plugins/sample"},
            "policy": {"installation": "AVAILABLE", "authentication": "ON_INSTALL"},
            "category": "Productivity",
        }
        self.catalog = {"name": "tt-agent-plugins", "plugins": [self.entry]}
        self.manifest = {
            "name": "sample",
            "version": "0.1.0",
            "skills": "./skills/",
            "hooks": "./hooks.json",
        }
        self.write_json(CATALOG, self.catalog)
        self.write_json(MANIFEST, self.manifest)
        self.write(SKILL, "---\nname: sample\ndescription: Sample skill.\n---\n")
        self.write_json(HOOKS, {
            "hooks": {"PreToolUse": [{
                "matcher": "Bash",
                "hooks": [{"type": "command", "command": "exit 42"}],
            }]},
        })

    def write(self, path, value):
        file = self.root / path
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(value, encoding="utf-8")

    def write_json(self, path, value):
        self.write(path, json.dumps(value))

    def run_validator(self):
        return subprocess.run(
            [sys.executable, str(VALIDATOR), str(self.root)],
            capture_output=True,
            text=True,
        )

    def assert_invalid(self, *messages):
        result = self.run_validator()
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        for message in messages:
            self.assertIn(message, result.stderr)

    def test_valid_marketplace_and_command_is_data(self):
        result = self.run_validator()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stderr, "")

    def test_catalog_duplicates_and_invalid_policy(self):
        self.entry["policy"]["installation"] = ["AVAILABLE"]
        self.catalog["plugins"].append(self.entry)
        self.write_json(CATALOG, self.catalog)
        self.assert_invalid(CATALOG, "policy.installation", "duplicate plugin sample")

    def test_catalog_source_must_match_name(self):
        self.entry["source"]["path"] = "./plugins/other"
        self.write_json(CATALOG, self.catalog)
        self.assert_invalid("source must be local with path ./plugins/sample")

    def test_manifest_identity_and_references(self):
        self.manifest.update(
            name="other",
            apps="./missing.json",
            mcpServers="../outside.json",
            interface={"screenshots": ["./missing.png"]},
        )
        self.write_json(MANIFEST, self.manifest)
        self.assert_invalid(MANIFEST, "name must match", "apps", "mcpServers", "screenshots[0]")

    def test_symlink_to_file_outside_plugin(self):
        outside = self.root / "outside.json"
        outside.write_text("{}", encoding="utf-8")
        (self.root / HOOKS).unlink()
        (self.root / HOOKS).symlink_to(outside)
        self.assert_invalid("hooks must point to an existing file within plugins/sample")

    def test_invalid_skill_and_hook(self):
        self.write(SKILL, "---\nname: other\n---\n")
        self.write_json(HOOKS, {"hooks": {"PreToolUse": [{"hooks": [{"type": "command"}]}]}})
        self.assert_invalid(SKILL, "skill name must match", "inline description", HOOKS, "nonempty command")

    def test_default_components_are_checked(self):
        del self.manifest["skills"]
        del self.manifest["hooks"]
        self.write_json(MANIFEST, self.manifest)
        self.write(SKILL, "# Missing frontmatter\n")
        self.write(HOOKS, "{")
        self.assert_invalid(SKILL, "frontmatter", HOOKS, "Expecting")

    def test_unregistered_plugin(self):
        self.write_json("plugins/other/.codex-plugin/plugin.json", {"name": "other"})
        self.assert_invalid("plugins/other/.codex-plugin/plugin.json", "missing from the marketplace")
