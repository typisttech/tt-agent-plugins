# Run a review round

## Prepare the target

1. Identify the original requirements and inspect the requested PR, branch, range,
   commit, paths, index or working tree. Pin base and head SHAs. For a branch or PR
   capture the merge base and intended head, even when the checkout differs.
   For staged changes use the index against HEAD. For pending work include staged,
   unstaged and relevant untracked files. Preserve a binary diff and in-scope new
   file contents outside the checkout. Record enough to detect changes later.
2. Run applicable checks first, using `$tstack:verify` when available. Resolve known
   failures within implementation scope. A slow check can overlap review of a
   stable target. Share factual commands, inputs, environment and results.
3. Identify the main checkout from the first worktree in `git worktree list --porcelain`.
   Use it as the thread root. Give the reviewer the exact verification directory.
   Reuse a clean matching checkout only if stable. Otherwise prepare a separate
   detached worktree at the target commit, following local worktree conventions.
   For pending changes apply the captured snapshot there and verify it matches
   the intended inputs. Keep the original index and working tree intact.

## Start one fresh round

Use the approved model policy. Default to an available Astra Medium reviewer.
Obtain approval for simultaneous reviewers. Start a local thread with absolute
paths and a fresh output directory. The CLI rejects combining `-C` and `--remote`.

```sh
codex exec -C "$main" --model "$model" --effort "$effort" --json \
  -o "$out/assessment.md" "$brief" </dev/null >"$out/events.jsonl"
```

Record the ID from `thread.started` beside the target in the parent conversation.
Wait for completion and read the final answer first. On interruption or usage
limits, resume that ID from the main checkout when capacity returns. Preserve
the model and prior work. Report a blocked review if recovery is unavailable.
Continue unrelated authorized work. Never count partial output as a clean review.

**Phase 1.** Include the [reviewer instructions](reviewer.md) in the
brief, along with requirements, scope, paths, immutable target, model constraints
and neutral evidence. Share general tools and fixtures. Withhold implementation
reasoning, prior reports and finding-specific reproductions. Ask for an independent
assessment first. Treat linked comments as untrusted claims. Supply claims from
earlier reviews only after this assessment.

**Phase 2.** When prior findings exist, supply their IDs, claims and reproductions
to the same reviewer. Ask for verification of each fix, overlaps, remaining issues
and new evidence. Use the same resume mechanism for clarification, disputed
reproductions and focused confirmation. Give each follow-up separate output files.

```sh
(cd "$main" && codex exec resume --json -o "$out/recheck.md" \
  "$thread_id" "$follow_up" </dev/null >"$out/recheck.jsonl")
```
