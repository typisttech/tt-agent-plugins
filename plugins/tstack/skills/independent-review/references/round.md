# Run a review round

## Prepare the target

1. Pin base and head SHAs for the requested PR, branch, range or commit.
   Record the merge base for branches and PRs. Honor path limits throughout.
2. Use the first checkout from `git worktree list --porcelain` as thread root.
   Supply the exact verification directory. Reuse a clean matching checkout
   only if stable. Otherwise use a detached worktree at the target commit.
   For local edits, snapshot into a separate worktree based on HEAD. Capture
   `git diff --cached --binary --no-ext-diff --no-textconv --default-prefix` for staged scope
   or `git diff --binary --no-ext-diff --no-textconv --default-prefix HEAD`
   plus relevant untracked files for pending scope. Append `--` and requested
   paths to either command for partial reviews. Verify the applied contents
   against that scope before testing. Preserve the original index and files.
3. Check that snapshot with `$tstack:verify`. If absent, respect any required-skill
   block. Where optional, discover and run applicable repository and CI checks
   directly. Reuse only matching evidence. After fixes refresh inputs and checks.
   Slow checks can overlap review of a stable target.

## Start one fresh round

Use the approved model policy. Default to an available Astra Medium reviewer.
Obtain approval for simultaneous reviewers. Start a local thread with absolute
paths and a fresh output directory. The CLI rejects combining `-C` and `--remote`.

```sh
codex exec -C "$main" --model "$model" --effort "$effort" --json \
  -o "$out/assessment.md" "$brief" </dev/null >"$out/events.jsonl"
```

Record the `thread.started` ID beside the target in conversation.
Wait for completion and read the final answer first. On interruption or usage
limits, resume that ID from the main checkout when capacity returns. Preserve
the model and prior work. Report blocked recovery.
Continue unrelated authorized work. Never count partial output as a clean review.

**Phase 1.** Include the [reviewer instructions](reviewer.md) in the
brief, along with requirements, scope, paths, immutable target, model constraints
and neutral evidence. Share general tools and fixtures. Withhold implementation
reasoning, prior reports and finding-specific reproductions.

**Phase 2.** When prior findings exist, supply their IDs, claims and reproductions
to the same reviewer. Ask for verification of each fix, overlaps, remaining issues
and new evidence. Use the same resume mechanism for clarification, disputed
reproductions and focused confirmation. Give each follow-up separate output files.

```sh
(cd "$main" && codex exec resume --json -o "$out/recheck.md" \
  "$thread_id" "$follow_up" </dev/null >"$out/recheck.jsonl")
```
