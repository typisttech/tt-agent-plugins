"""Exercise coordination against local repositories and an offline gh response."""

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[2] / "plugins/ttstack/skills/coordinate/scripts/coordinate.py"


class CoordinateTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name).resolve()
        self.env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        self.env.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")
        self.repo = self.root / "other"
        self.work = self.root / "work"
        self.git(self.root, "init", "-q")
        self.git(self.root, "init", "-q", "-b", "main", self.repo)
        self.git(self.repo, "config", "user.email", "test@example.org")
        self.git(self.repo, "config", "user.name", "Test")
        self.git(self.repo, "commit", "-qm", "base", "--allow-empty")
        self.base = self.git(self.repo, "rev-parse", "HEAD")
        self.file = Path(self.call("add", self.repo, self.work, "topic", "main", self.base))

    def git(self, cwd, *args):
        return subprocess.check_output(["git", *args], cwd=cwd, env=self.env, text=True).strip()

    def call(self, operation, *args, fails=False):
        result = subprocess.run(
            [sys.executable, SCRIPT, operation, "effort", "change", *args],
            cwd=self.root, env=self.env, capture_output=True, text=True,
        )
        self.assertEqual(result.returncode == 0, not fails, result.stderr)
        return result.stdout.strip()

    def test_isolated_index_and_retained_record(self):
        self.assertEqual(self.file, self.root / ".git/coordinate/effort/state.json")
        self.assertEqual(self.git(self.work, "rev-parse", "HEAD"), self.base)
        original = self.file.read_bytes()
        self.call("add", self.repo, self.root / "new", "new", "main", self.base, fails=True)
        self.assertEqual(original, self.file.read_bytes())
        data = self.work / "data"
        data.write_bytes(b"index\0")
        self.git(self.work, "add", "data")
        tree = self.git(self.work, "write-tree")
        data.write_bytes(b"other")
        (self.work / "extra").touch()
        snapshot = self.root / "review"
        self.assertEqual(self.call("snapshot", snapshot), f"{self.base} {tree}")
        self.assertEqual((snapshot / "data").read_bytes(), b"index\0")
        self.assertFalse((snapshot / "extra").exists())
        self.assertEqual(data.read_bytes(), b"other")
        self.assertEqual(self.git(self.work, "write-tree"), tree)
        self.call("snapshot", snapshot, fails=True)

    def test_publication_requires_matching_trees_and_refs(self):
        (self.work / "data").touch()
        self.git(self.work, "add", "data")
        state = json.loads(self.file.read_text())
        state["change"]["reviewed_head"] = self.base
        state["change"]["reviewed_tree"] = self.git(self.work, "write-tree")
        self.file.write_text(json.dumps(state))
        self.call("check", fails=True)
        self.git(self.work, "commit", "-qm", "change")
        head = self.git(self.work, "rev-parse", "HEAD")
        self.assertEqual(self.call("check"), head)
        gh = self.root / "gh"
        gh.write_text('#!/bin/sh\ntest "$*" = "api repos/team/project/pulls/1" && echo "$PR"\n')
        gh.chmod(0o755)
        self.env["PATH"] = str(self.root) + os.pathsep + self.env["PATH"]
        pr = dict(state="open", head=dict(sha=head, ref="topic", repo={"full_name": "fork/project"}),
                  base=dict(sha=self.base, ref="main"))
        args = ("remote", "team/project", "1", "fork/project", head, self.base)
        self.env["PR"] = json.dumps(pr)
        self.assertEqual(self.call(*args), head)
        self.env["PR"] = json.dumps(dict(pr, state="closed"))
        self.call(*args, fails=True)
        for side, field, wrong in (
            ("head", "repo", {"full_name": "elsewhere/project"}),
            ("head", "sha", self.base),
            ("head", "ref", "other"),
            ("base", "sha", head),
            ("base", "ref", "other"),
        ):
            changed = json.loads(json.dumps(pr))
            changed[side][field] = wrong
            self.env["PR"] = json.dumps(changed)
            self.call(*args, fails=True)

        self.git(self.work, "commit", "-qm", "extra", "--allow-empty")
        self.call("check", fails=True)


if __name__ == "__main__":
    unittest.main()
