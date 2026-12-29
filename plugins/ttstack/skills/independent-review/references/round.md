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
3. Check that snapshot with `$ttstack:verify`. If absent, respect any required-skill
   block. Where optional, discover and run applicable repository and CI checks
   directly. Reuse only matching evidence. After fixes refresh inputs and checks.
   Slow checks can overlap review of a stable target.

## Start one fresh round

Apply the user's model and effort choices and the active approval policy.
Use policy defaults for unspecified settings. Omit flags without a selection
to inherit CLI defaults. Get approval for concurrent reviewers.

Use absolute paths and a fresh output directory. The CLI rejects `-C` with `--remote`.

Include the [reviewer instructions](reviewer.md), requirements, scope, paths,
pinned target, model constraints and neutral evidence in the brief. Share
general tools and fixtures. Withhold implementation reasoning, previous
reports and finding-specific reproductions until the first assessment ends.

```sh
codex exec -C "$main" ${model:+--model "$model"} ${effort:+--effort "$effort"} --json \
  -o "$out/assessment.md" "$brief" </dev/null >"$out/events.jsonl"
```

If launch fails before `thread.started`, report the review as blocked.
Otherwise record the thread ID with the target. Wait for completion and
read the final answer first. Partial output cannot establish a clean review.

## Resume the same thread

- After the first assessment, supply any previous IDs, claims and reproductions.
  Ask which fixes hold, which findings overlap and what remains.
- For interruptions or usage limits, resume with the same model when capacity
  returns. Report blocked recovery and continue unrelated authorized work.
- Use separate output files for each clarification or focused recheck.

```sh
(cd "$main" && codex exec resume --json -o "$out/recheck.md" \
  "$thread_id" "$follow_up" </dev/null >"$out/recheck.jsonl")
```
