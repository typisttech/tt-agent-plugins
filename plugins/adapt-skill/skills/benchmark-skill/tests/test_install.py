"""Test frozen benchmark installations without model calls."""

import hashlib
import json
import select
import shutil
import subprocess
import sys
import tempfile
import tomllib
import unittest
from pathlib import Path
from unittest.mock import Mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import benchmark as b
from benchmark_install import check_snapshot, install


class Install(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.checks = {"skills": "pass", "resources": "pass"}
        self.validate = Mock(return_value=self.checks)

    def skill(self, path):
        path.mkdir(parents=True)
        entry = path / "SKILL.md"
        entry.write_text(f"---\nname: {path.name}\ndescription: Test {path.name}.\n---\n")
        return path

    def plugin(self, name, *, with_skill=False):
        path = self.root / name
        path.mkdir()
        (path / "plugin.json").write_text(
            json.dumps(
                {
                    "$schema": "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json",
                    "name": name,
                    "version": "1.0.0",
                    "description": "Test plugin.",
                }
            )
        )
        if with_skill:
            self.skill(path / "skills/example")
        return path

    def start_session(self, prefix):
        with subprocess.Popen(
            [*prefix, "codex", "app-server"],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            bufsize=0,
        ) as process:
            def request(id, method, params):
                data = json.dumps({"id": id, "method": method, "params": params}) + "\n"
                process.stdin.write(data.encode())
                while select.select([process.stdout], [], [], 10)[0]:
                    response = json.loads(process.stdout.readline())
                    if response.get("id") == id:
                        return response["result"]
                self.fail(f"Codex did not answer {method}")

            try:
                initialized = request(
                    0, "initialize", {"clientInfo": {"name": "benchmark-tests", "version": "1.0.0"}}
                )
                self.assertEqual(initialized["codexHome"], "/home/.codex")
                process.stdin.write(b'{"method":"initialized"}\n')
                thread = request(1, "thread/start", {"cwd": "/work"})["thread"]
                request(2, "thread/name/set", {"threadId": thread["id"], "name": "benchmark"})
                return thread["path"]
            finally:
                process.kill()

    def test_baseline_is_generated_without_validation_or_install(self):
        mounts, evidence = install(self.root / "baseline", (), self.validate)
        ((config, destination),) = mounts
        self.assertEqual(destination, "/home/.codex/config.toml")
        self.assertEqual(tomllib.loads(config.read_text()), {"skills": {"bundled": {"enabled": False}}})
        self.assertEqual(evidence["checks"], {})
        self.assertEqual(evidence["sources"], [])
        self.assertEqual(evidence["skill_hashes"], [])
        self.validate.assert_not_called()

    def test_standalone_sources_are_frozen_and_content_identified(self):
        one = self.skill(self.root / "one")
        two = self.skill(self.root / "benchmark-skill")
        archive = one / "evals/runs/first"
        archive.mkdir(parents=True)
        (archive / "environment.json").write_text("{}")
        (two / "tests").mkdir()
        (two / "tests/test_runner.py").write_text("raise RuntimeError()")
        root = archive / "installations/0"
        mounts, evidence = install(
            root, (one, two), self.validate,
            grading_inputs={archive / "environment.json", two / "tests"},
        )
        self.validate.assert_called_once_with((root / "skills/one", root / "skills/benchmark-skill"))
        staged = root / "skills/one"
        self.assertIn((staged, "/home/.codex/skills/one"), mounts)
        self.assertFalse((staged / "evals").exists())
        self.assertFalse((root / "skills/benchmark-skill/tests").exists())
        hashes = [hashlib.sha256((skill / "SKILL.md").read_bytes()).hexdigest() for skill in (one, two)]
        self.assertEqual(evidence["skill_hashes"], sorted(hashes))
        _, same = install(self.root / "same", (two, one), self.validate)
        self.assertEqual(same["sha256"], evidence["sha256"])
        (one / "SKILL.md").write_text("changed")
        self.assertNotEqual((staged / "SKILL.md").read_text(), "changed")
        _, changed = install(self.root / "changed", (one, two), self.validate)
        self.assertNotEqual(changed["sha256"], evidence["sha256"])

    def test_installation_inside_an_included_source_path_is_rejected(self):
        source = self.skill(self.root / "one")
        with self.assertRaisesRegex(ValueError, "invalid installation source"):
            install(source / "evals-copy/runs/first/installations/0", (source,), self.validate)
        self.validate.assert_not_called()

    def test_staging_rejects_graders_controls_and_hardlinks(self):
        loose = self.skill(self.root / "loose")
        checks = loose / "checks"
        checks.mkdir()
        grader = checks / "verify"
        grader.write_text("grader")
        plugin = self.plugin("trial")
        (plugin / "reference").hardlink_to(grader)
        control = plugin / "control.json"
        control.write_text("{}")

        for index, (source, protected) in enumerate(((loose, checks), (plugin, checks), (plugin, control))):
            with self.subTest(source=source.name, protected=protected.name):
                with self.assertRaisesRegex(ValueError, "installation source exposes grading material"):
                    install(
                        self.root / f"install-{index}", (source,), self.validate,
                        grading_inputs={protected},
                    )
        self.validate.assert_not_called()

    def test_snapshot_detects_config_edits_and_loose_skill_tree_changes(self):
        skill = self.skill(self.root / "one")
        paths = ("config.toml", "skills/one/SKILL.md", "skills/one/extra.md")
        for index, relative in enumerate(paths):
            with self.subTest(path=relative):
                root = self.root / f"install-{index}"
                mounts, evidence = install(root, (skill,), self.validate)
                check_snapshot(mounts, evidence)
                (root / relative).write_text("host edit")
                with self.assertRaisesRegex(ValueError, "prepared installation changed"):
                    check_snapshot(mounts, evidence)

    def test_validation_must_include_package_before_installation(self):
        def inspect(sources):
            catalog = json.loads((sources[0].parents[1] / ".agents/plugins/marketplace.json").read_text())
            self.assertEqual(catalog["plugins"][0]["source"]["path"], "./plugins/trial")
            return self.validate(sources)

        with self.assertRaisesRegex(ValueError, "static installation validation"):
            install(self.root / "install", (self.plugin("trial"),), inspect)
        self.validate.assert_called_once()

    def test_nonempty_installation_requires_validation(self):
        with self.assertRaisesRegex(ValueError, "provide static validation"):
            install(self.root / "install", (self.skill(self.root / "example"),), None)

    def test_validation_cannot_change_frozen_source(self):
        def mutate(sources):
            (sources[0] / "SKILL.md").write_text("changed")
            return self.checks

        with self.assertRaisesRegex(ValueError, "changed during validation"):
            install(self.root / "install", (self.skill(self.root / "example"),), mutate)

    @unittest.skipUnless(shutil.which("bwrap") and shutil.which("codex"), "requires bwrap and Codex")
    def test_offline_plugin_install_and_read_only_inference_mounts(self):
        plugin = self.plugin("adapt-skill", with_skill=True)
        another_plugin = self.plugin("another")
        loose_skill = self.skill(self.root / "loose")
        tests = plugin / "skills/benchmark-skill/tests"
        tests.mkdir(parents=True)
        (tests / "test_runner.py").write_text("raise RuntimeError()")
        archive = plugin / "evals/runs/first"
        archive.mkdir(parents=True)
        (archive / "environment.json").write_text("{}")
        root = archive / "installations/0"
        mounts, evidence = install(
            root,
            (plugin, another_plugin, loose_skill),
            Mock(return_value=dict(self.checks, package="pass")),
            grading_inputs={archive / "environment.json", tests},
        )
        self.assertFalse((root / "marketplace/plugins/adapt-skill/skills/benchmark-skill/tests").exists())
        self.assertFalse((root / "marketplace/plugins/adapt-skill/evals").exists())
        self.assertFalse((root / "cache/benchmark/adapt-skill/1.0.0/evals").exists())
        config = tomllib.loads((root / "config.toml").read_text())
        self.assertEqual(
            config,
            {
                "plugins": {
                    "adapt-skill@benchmark": {"enabled": True},
                    "another@benchmark": {"enabled": True},
                },
                "skills": {"bundled": {"enabled": False}},
            },
        )
        self.assertEqual(len(evidence["sources"]), 3)

        def attempt(number):
            work, home = self.root / f"work-{number}", self.root / f"home-{number}"
            work.mkdir()
            home.mkdir()
            prefix = b.sandbox(work, home=home, mounts=mounts)
            prefix.remove("--share-net")
            return prefix

        first = attempt(1)
        session = self.start_session(first)
        self.assertTrue(Path(session).is_relative_to("/home/.codex/sessions"))
        b.run(first, "test", "-f", session)
        b.run(
            first, "python3", "-I", "-c", """
import errno
import os
import sys
from pathlib import Path

for path in sys.argv[1:]:
    assert not os.path.lexists(path), path
for path in (
    "/home/.codex/config.toml",
    "/home/.codex/skills/loose/SKILL.md",
    "/home/.codex/plugins/cache/benchmark/adapt-skill/1.0.0/skills/example/SKILL.md",
):
    try:
        with open(path, "ab"):
            raise AssertionError(path)
    except OSError as error:
        assert error.errno == errno.EROFS, (path, error)
Path("/work/first").touch()
""",
            str(self.root), "/market", "/marketplace",
        )
        b.run(
            attempt(2), "sh", "-ec",
            'test ! -e "$1" && test ! -e /work/first',
            "attempt", session,
        )
        check_snapshot(mounts, evidence)
        (root / "cache/benchmark/adapt-skill/1.0.0/skills/example/SKILL.md").write_text("host edit")
        with self.assertRaisesRegex(ValueError, "prepared installation changed"):
            check_snapshot(mounts, evidence)


if __name__ == "__main__":
    unittest.main()
