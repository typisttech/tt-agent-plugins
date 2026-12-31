---
name: coordinate
description: Use when explicitly asked to coordinate dependent GitHub pull requests within or across repositories.
---

# Coordinate changes

Pin each repository, branch, base SHA and dependency. Work sequentially.
Parallelize only independent scopes in different worktrees. Check model
availability once per batch where allowed. Honor model and approval limits.

## Keep one record per effort

Run [coordinate.py](scripts/coordinate.py) with Python 3 from one coordinating
repository. Use absolute paths. Create each worktree with
`add EFFORT KEY REPO WORKTREE BRANCH BASE START`. Use the target branch
name for BASE and a verified local commit for START. Across repositories,
pin the dependency separately from the destination's starting commit.

Only the parent writes `coordinate/EFFORT/state.json` under the Git common
directory. Update each change key with dependencies, base SHA, thread IDs
by role, snapshot paths and trees, checks, findings, evidence, dispositions,
commit, push result, PR URL and confirmed refs. Keep detailed logs alongside.
Omit timestamps. Retain every worktree and artifact.

On recovery, reconcile records with `git worktree list --porcelain`, status,
index trees, local and remote refs and live PRs. Look up existing PRs by
repository and branch before retrying. Stop on unexplained drift.

## Implement and review

1. Default to a separate [implementation thread](references/threads.md) per
   change. Check the staged scope and dependency contracts yourself.
2. Run `snapshot EFFORT KEY NEW_PATH`. Record HEAD and the staged tree.
   Run `$ttstack:verify` in the detached snapshot. Compare its index against
   the pinned merge base with `git diff --cached MERGE_BASE`.
3. Apply `$ttstack:independent-review` to that snapshot. Replace its CLI
   launch with a fresh Astra Medium subagent using `fork_turns="none"`.
   Give it the [reviewer instructions](../independent-review/references/reviewer.md),
   requirements, exact paths, refs and neutral evidence. Share earlier
   findings only after its assessment. Adjudicate every finding yourself.
4. Refresh snapshots and checks after edits. Reuse a reviewer across
   revisions only for narrow fixes. After clean review, set `reviewed_head`
   and `reviewed_tree` from the snapshot. Clear both when inputs change.

## Publish within authorization

Confirm HEAD and index still match the snapshot. Commit the index.
Run `check EFFORT KEY`. The commit must match the reviewed tree and
have the reviewed HEAD as its sole parent.
Push only the returned commit. Confirm the branch SHA with `git ls-remote`.
Create or update the PR. Verify its state, head and pinned base with
`remote EFFORT KEY BASE_REPO NUMBER HEAD_REPO COMMIT BASE_SHA`.
Use `owner/name` for both repositories. Stop on any mismatch.

Propagate parent changes in dependency order only with explicit authorization.
Stop on ambiguous conflicts. Repeat checks and review for affected changes.
Never merge PRs automatically. Report brief results, blockers and record path.
