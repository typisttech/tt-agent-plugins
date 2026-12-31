"""Run from the coordinating repository. See SKILL.md for arguments."""

import json
import re
import subprocess
import sys
from pathlib import Path


def git(path, *args):
    return subprocess.check_output(["git", "-C", path, *args], text=True).strip()


def require(condition, message):
    if not condition:
        raise SystemExit(message)


def main(action, effort, key, *args):
    require(re.fullmatch(r"[\w-]+", effort), "Invalid effort name")
    root = Path(git(".", "rev-parse", "--path-format=absolute", "--git-common-dir"))
    file = root / "coordinate" / effort / "state.json"
    changes = json.loads(file.read_text()) if file.exists() else {}
    if action == "add":
        repo, path, branch, base, start = args
        require(key not in changes, "Change already recorded")
        path = Path(path).resolve()
        sha = git(repo, "rev-parse", "--verify", "--end-of-options", start + "^{commit}")
        git(repo, "worktree", "add", "-b", branch, str(path), sha)
        changes[key] = dict(repo=str(Path(repo).resolve()), worktree=str(path),
                            branch=branch, base=base, start=sha,
                            threads=[], findings=[], reviewed_head=None, reviewed_tree=None, publication=None)
        file.parent.mkdir(parents=True, exist_ok=True)
        draft = file.with_suffix(".new")
        draft.write_text(json.dumps(changes, indent=2) + "\n")
        draft.replace(file)
        print(file)
        return

    change = changes[key]
    path = change["worktree"]
    require(git(path, "rev-parse", "--show-toplevel") == path, "Wrong worktree")
    branch = change["branch"]
    require(git(path, "symbolic-ref", "HEAD") == "refs/heads/" + branch, "Wrong branch")
    head = git(path, "rev-parse", "HEAD")
    if action == "snapshot":
        target, = args
        target = str(Path(target).resolve())
        require(not Path(target).exists(), "Use a new snapshot path")
        tree = git(path, "write-tree")
        git(path, "worktree", "add", "--detach", "--no-checkout", target, head)
        git(target, "read-tree", "--reset", "-u", "--no-sparse-checkout", tree)
        require(git(target, "write-tree") == tree, "Snapshot mismatch")
        print(head, tree)
        return

    require(action in ("check", "remote"), "Unknown operation")
    require(git(path, "rev-parse", "HEAD^{tree}") == change["reviewed_tree"],
            "Commit differs from reviewed tree")
    require(git(path, "show", "-s", "--format=%P", head) == change.get("reviewed_head"),
            "Expected one commit on the reviewed HEAD")
    if action == "remote":
        repo, number, source, expected, base_sha = args
        pr = json.loads(subprocess.check_output(["gh", "api", f"repos/{repo}/pulls/{number}"]))
        require(head == expected and pr["base"]["sha"] == base_sha
                and pr["head"]["repo"]["full_name"] == source
                and pr["state"] == "open" and pr["head"]["sha"] == head
                and pr["head"]["ref"] == branch and pr["base"]["ref"] == change["base"],
                "PR state, head or base mismatch")
    print(head)


if __name__ == "__main__":
    main(*sys.argv[1:])
