"""Report clear dependencies on local work or review history in maintained docs."""

import re
import subprocess
from pathlib import Path

SKIP = {"fixtures", "generated", "vendor", "node_modules", "dist", "build", "__pycache__"}
RULES = {
    "pull request history": (
        r"\b(?:PR|pull request)\s*#\d+\b"
        r"|\b(?:see|from|in|after|before|by) (?:PR|pull request) \d+\b"
        r"|\btypisttech/tt-agent-plugins(?:/pull/|#)\d+"
    ),
    "Codex thread": (
        r"codex://threads?/[\da-z]|chatgpt\.com/codex/(?:tasks?|threads?)/[\da-z]"
        r"|\b(?:codex|thread|thread[_ -]id)[\s:=\"'`-]+[\da-f]{8}(?:-[\da-f]{4}){3}-[\da-f]{12}\b"
    ),
    "stack order": (
        r"\b(?:PR|pull request)(?: \d+)? (?:in|of) (?:this|the) stack\b"
        r"|\b(?:stacked on(?: top of)?|stacks on|lands? after|merge after) (?:PR )?#\d+"
        r"|\b(?:PR|part) \d+(?: of |/)\d+ in (?:this|the) stack\b"
        r"|\bstack order:\s*(?:PR )?#?\d+"
    ),
    "local path": r"(?<![\w/])/(?:private/)?(?:tmp|var/tmp|var/folders|Users/[\w.-]+|home/[\w-]+)/[\w.~-]+",
}


def documents():
    paths = subprocess.check_output([
        "git", "ls-files", "-z", "--cached", "--others",
        "--exclude-per-directory=.gitignore", "--exclude=.agents/skills/",
    ])
    for name in paths.decode().split("\0"):
        path = Path(name)
        if path.suffix.lower() not in {".md", ".mdx", ".rst", ".adoc", ".txt"}:
            continue
        if SKIP.intersection(path.parts):
            continue
        if "evals" in path.parts and {"runs", "studies", "retired", "evidence"}.intersection(path.parts):
            continue
        if path.is_file() and not path.is_symlink():
            yield path


def main():
    failed = False
    for path in documents():
        for number, line in enumerate(path.read_text().splitlines(), 1):
            # External citations can include the source PR number in the link label.
            line = re.sub(r"\[[^\]]+\]\((https://github\.com/[^ )]+/pull/\d+[^ )]*)\)", r"\1", line)
            for reason, pattern in RULES.items():
                if match := re.search(pattern, line, re.I):
                    print(f"{path}:{number}: {reason}: {match[0]}")
                    failed = True
    return failed


if __name__ == "__main__":
    raise SystemExit(main())
