# Implementation threads

Give each implementer the goal, constraints, worktree, pinned inputs, allowed
files and checks. Request staged changes, tree ID, evidence, limits or a
blocking question as the final answer. Reserve review, commits, pushes and
PRs for the parent. Forbid nested reviews.

Use absolute paths and a fresh output directory per turn. Record the ID
from `thread.started` immediately.

```sh
codex exec -C "$worktree" --model "$model" --effort "$effort" --json \
  -o "$out/result" "$brief" </dev/null >"$out/events.jsonl"
```

Read the final answer first. For a suspected question or stall, inspect
only recent messages, for example
`tail -n 20 "$out/events.jsonl" | jq -r 'select(.item.type=="agent_message") | .item.text' | tail -c 2000`.
Check process and diff progress before intervening. Steer only to answer
a blocker, correct drift or deliver a changed constraint.
Use `codex queue --thread "$id" --message "$answer"` where supported.
Confirm receipt. A queued message can wait until the next turn.

After the turn stops, resume by ID with only the answer or remaining work.

```sh
(cd "$worktree" && codex exec resume --json -o "$out/result" \
  "$id" "$follow_up" </dev/null >"$out/events.jsonl")
```

If stuck, interrupt the owned process and confirm it stopped. Inspect the
index and files before resuming. If recovery fails or the stall repeats,
start a replacement with the same scope, current diff, verified results
and open question. Preserve both IDs. Never run two writers in one worktree.
