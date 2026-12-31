"""Check which documentation the local command reports."""

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


class Documentation(unittest.TestCase):
    def test_durable_sources_and_local_history(self):
        root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        subprocess.run(["git", "init", "-q"], cwd=root, check=True)

        def check():
            return subprocess.run([sys.executable, Path(__file__).resolve().with_name("check_docs.py")],
                                  cwd=root, text=True, capture_output=True)

        for folder in ("evals/a/runs/run", "evals/a/studies", "fixtures", "generated", "vendor",
                       ".agents/skills/dependency"):
            (root / folder).mkdir(parents=True)
            (root / folder / "README.md").write_text("See PR #123.")
        (root / "SOURCES.md").write_text(
            "[PR #12](https://github.com/other/project/pull/12)\n"
            "https://github.com/typisttech/tt-agent-plugins/issues/9\n"
            "See commit 11ac123. Run `gh pr view 123`. Use PR #<number>.\n"
            "Use codex://threads/<id>. Set thread_id to <id>. Read /home/.codex/config.toml.\n"
        )
        clean = check()
        self.assertEqual(clean.returncode, 0, clean.stdout + clean.stderr)

        examples = {
            "docs/adr/decision.md": "Introduced in PR #123.",
            "docs/adr/cleanup.md": "We folded the cleanup planned for PR 5 into PR 4 of this stack.",
            "plugins/a/README.md": "See https://github.com/typisttech/tt-agent-plugins/pull/42.",
            "doc/setup.md": "Run from /Users/alex/work/scratch.",
            "GLOSSARY-MAP.md": "codex://threads/abc",
            "plugins/a/GLOSSARY.md": "Codex thread 12345678-abcd-1234-abcd-123456789abc",
            "skills/a/SKILL.md": "See the next PR in this stack.",
            "AGENTS.md": "Read /tmp/work/report.",
            "skills/a/references/check.md": "Stacked on #45.",
        }
        for name, line in examples.items():
            (root / name).parent.mkdir(parents=True, exist_ok=True)
            (root / name).write_text("# Title\n" + line)
        subprocess.run(["git", "add", "docs"], cwd=root, check=True)
        result = check()
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertCountEqual([line.split(":2:")[0] for line in result.stdout.splitlines()], examples)


if __name__ == "__main__":
    unittest.main()
