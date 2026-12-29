"""Check the staged and pending capture commands in the review procedure."""

import os
import re
import subprocess
import tempfile
import unittest
from pathlib import Path

PROCEDURE = (
    Path(__file__).resolve().parents[2]
    / "plugins/tstack/skills/independent-review/references/round.md"
)


class SnapshotTest(unittest.TestCase):
    def test_patch_ignores_display_drivers(self):
        commands = re.findall(r"`git diff ([^`]+)`", PROCEDURE.read_text())
        self.assertEqual(len(commands), 2)
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
            env.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")

            def git(*args):
                return subprocess.check_output(["git", *args], cwd=root, env=env)

            git("init", "-q")
            path = root / "data.bin"
            path.write_bytes(b"base\0")
            git("add", "data.bin")
            git(
                "-c",
                "user.name=Test",
                "-c",
                "user.email=test@example.org",
                "commit",
                "-qm",
                "base",
            )
            path.write_bytes(b"staged\0")
            git("add", "data.bin")
            path.write_bytes(b"pending\0")

            (root / ".gitattributes").write_text("data.bin diff=display\n")
            for scope, args, expected in (
                ("staged", commands[0], b"staged\0"),
                ("pending", commands[1], b"pending\0"),
            ):
                for driver in ("external", "textconv"):
                    with self.subTest(scope=scope, driver=driver):
                        setting = (
                            "diff.external"
                            if driver == "external"
                            else "diff.display.textconv"
                        )
                        patch = git(
                            "-c",
                            setting + "=true",
                            "diff",
                            *args.split(),
                            "--",
                            "data.bin",
                        )
                        self.assertTrue(patch)
                        target = root / f"{scope}-{driver}"
                        git("worktree", "add", "-q", "--detach", str(target), "HEAD")
                        subprocess.run(
                            ["git", "apply", "-"],
                            cwd=target,
                            input=patch,
                            env=env,
                            check=True,
                        )
                        self.assertEqual((target / "data.bin").read_bytes(), expected)


if __name__ == "__main__":
    unittest.main()
