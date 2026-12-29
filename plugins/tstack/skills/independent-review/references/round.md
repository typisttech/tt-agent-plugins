# Run a review round

## Prepare the target

1. Pin the requested PR, branch, range, commit or paths by base and head SHA.
   Record the merge base for branches and PRs. For pending work save the binary
   diff against HEAD and relevant untracked files outside the checkout.
2. Identify the main checkout from the first worktree in `git worktree list --porcelain`.
   Use it as the thread root. Give the reviewer the exact verification directory.
   Reuse a clean matching checkout only if stable. Otherwise prepare a separate
   detached worktree at the target commit, following local worktree conventions.
   For staged or pending changes, apply the snapshot on its HEAD base in a
   separate worktree. For staged-only scope apply only `git diff --cached --binary`
   output. Verify the resulting contents against the target before testing.
   Preserve the original index and files.
3. Run checks in that directory using `$tstack:verify` when available. Reuse
   evidence only for matching inputs. After fixes, refresh the snapshot and
   checks. Slow checks may overlap review of a stable target. Share commands,
   inputs, environment and results.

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
