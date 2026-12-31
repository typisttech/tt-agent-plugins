"""Exercise the local budget command with Git histories and plugin-eval report fields."""

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

CHECK = Path(__file__).with_name("check_tokens.py").resolve()


class Tokens(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.env = {"PATH": str(self.root), "CODEX_HOME": str(self.root), "HOME": str(self.root)}
        (self.root / "git").symlink_to(shutil.which("git"))
        self.cli = self.root / "plugin-eval"
        self.cli.write_text(f"""#!{sys.executable}
import sys
from pathlib import Path
command, path, flag, fmt = sys.argv[1:]
assert (command, flag, fmt) == ("analyze", "--format", "json")
print((Path(path) / "references" / "report.json").read_text())
""")
        self.cli.chmod(0o755)
        self.git("init", "-q", "-b", "main")
        self.save()

    def git(self, *args):
        return subprocess.check_output(["git", *args], cwd=self.root, env=self.env)

    def save(self):
        if (self.root / "plugins").exists():
            self.git("add", "plugins")
        self.git("-c", "user.name=Test", "-c", "user.email=test@example.org",
                 "-c", "commit.gpgsign=false", "commit", "-qm", "base", "--allow-empty")

    def check(self, *args, status=0):
        result = subprocess.run([sys.executable, CHECK, *args], cwd=self.root, env=self.env,
                                text=True, capture_output=True)
        self.assertEqual(result.returncode, status, result.stdout + result.stderr)
        return result.stdout

    def skill(self, name, deferred=10, invoke=650):
        plugin, skill = name.split(":")
        root = self.root / "plugins" / plugin / "skills" / skill
        (root / "references").mkdir(parents=True, exist_ok=True)
        (root / "SKILL.md").write_text(f"---\nname: {skill}\n---\n")
        report = {"target": {"kind": "skill"}, "budgets": {}, "checks": []}
        for field, value, limit in [("trigger", 35, 150), ("invoke", invoke, 900),
                                    ("deferred", deferred, 1200)]:
            key = field + "_cost_tokens"
            band = "excessive" if value > limit else "heavy" if field == "invoke" else "good"
            report["budgets"][key] = dict(value=value, band=band, thresholds={"heavyMax": limit})
            if band != "good":
                report["checks"].append(dict(id=key + "-budget-high", category="budget",
                                             status="fail" if band == "excessive" else "warn"))
        (root / "references/report.json").write_text(json.dumps(report))
        return root

    def test_merge_base_and_cumulative_resource_growth(self):
        self.skill("a:one")
        self.save()
        self.git("switch", "-qc", "parent")
        self.skill("a:one", 20)
        self.save()
        self.git("branch", "topic")
        self.skill("a:one", 30)
        self.save()
        self.git("switch", "-q", "topic")
        self.skill("a:one", 45)
        out = self.check("--base", "parent", "--original-base", "main")
        self.assertIn("deferred 45 (+25)", out)
        self.assertIn("deferred 45 (+35)", out)
        self.assertIn("warn", out)
        self.assertEqual(self.git("diff", "--cached", "--name-only"), b"")

    def test_staged_resource_and_ignored_file(self):
        skill = self.skill("a:one", 1234)
        self.save()
        (self.root / ".gitignore").write_text("*.txt\n")
        resource = skill / "extra.txt"
        resource.write_text("ignored")
        self.assertIn("No changed skills", self.check())
        self.git("add", "-f", str(resource))
        staged = self.git("write-tree")
        self.assertIn("FAIL deferred_cost_tokens-budget-high", self.check(status=1))
        self.assertEqual(staged, self.git("write-tree"))

    def test_moves_and_removals_do_not_gate_on_old_failures(self):
        old = self.skill("a:old")
        gone = self.skill("a:gone", 1300)
        self.save()
        old.rename(old.with_name("new"))
        shutil.rmtree(gone)
        self.skill("b:added")
        out = self.check()
        self.assertIn("renamed a:old -> a:new", out)
        self.assertIn("removed a:gone", out)
        self.assertIn("added b:added", out)

    def test_exceptions_match_plugin_skill_and_finding(self):
        self.skill("adapt-skill:benchmark-skill", 53800)
        self.skill("go:go", 3769)
        out = self.check("--verbose")
        self.assertEqual(out.count("excepted fail deferred_cost_tokens-budget-high"), 2)
        self.assertEqual(out.count("warn invoke_cost_tokens-budget-high"), 2)
        self.assertIn("Python source", out)
        self.assertIn("selects guides by task", out)

        self.skill("adapt-skill:benchmark-skill", 53800, 901)
        self.skill("go:go", 3769, 901)
        for name in ("other:benchmark-skill", "adapt-skill:other", "other:go", "go:other"):
            self.skill(name, 3769)
        out = self.check(status=1)
        self.assertEqual(out.count("FAIL deferred_cost_tokens-budget-high"), 4)
        self.assertEqual(out.count("FAIL invoke_cost_tokens-budget-high"), 2)
        self.assertIn("901/900", out)

    def test_blocked_inputs_do_not_hide_independent_failures(self):
        bad = self.skill("a:bad")
        (bad / "references/report.json").write_text("{}")
        self.skill("b:large", 1234)
        out = self.check("--base", "missing", "--original-base", "main", status=2)
        self.assertIn("BLOCKED missing", out)
        self.assertIn("BLOCKED added a:bad", out)
        self.assertIn("FAIL deferred_cost_tokens-budget-high", out)

    def test_missing_cli_and_installed_source(self):
        self.skill("a:one")
        source = self.root / "plugins/cache/vendor/plugin-eval/version/scripts/plugin-eval.js"
        source.parent.mkdir(parents=True)
        script = self.cli.read_text()
        self.cli.unlink()
        self.assertIn("BLOCKED", self.check(status=2))
        source.write_text(script)
        self.assertIn("node required", self.check(status=2))
        (self.root / "node").symlink_to(sys.executable)
        self.assertIn("added a:one", self.check())


if __name__ == "__main__":
    unittest.main()
