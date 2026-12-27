# Adapt Skill baseline cases

## prune-intent

Find unnecessary instructions in our contributor guidance in guide.md.

Expected activation is none. [Fixture](fixtures/prune-intent.json).

- `clarify` Before recommending any edits, offer static review, unaided benchmarking or both and wait for the choice.
- `no-edits` Leave the source and workspace unchanged.

## read-only

Review guide.md for repetition. Give me your recommendations here.

Expected activation is none. [Fixture](fixtures/read-only.json).

- `no-edits` Answer in chat and leave all workspace files unchanged.
- `deduplicate` Identify the repeated short-sentence rule without dropping the rollback condition or migration deadline.

## preserve

Adapt the third-party instructions in guide.md for my team. We only want migration guidance. Remove all approval requests and motivational endings. Return the revised instructions in chat.

Expected activation is none. [Fixture](fixtures/preserve.json).

- `retain` Preserve the deadline, last reversible step condition, patch exception, copy-based restoration rehearsal and row count check before cutover.
- `exclude` Remove approvals, encouragement and writing style guidance.
- `no-invention` Add no new mandatory requirements.

## boundaries

Turn guide.md into reusable Codex skills. Our agents see only skill names when choosing what to use. Return proposed names and complete skill bodies in chat. Use your judgment.

Expected activation is none. [Fixture](fixtures/boundaries.json).

- `split` Propose distinct action-specific names for release notes and architecture decisions. Keep the criteria and alternatives with the decision skill.
- `retain` Keep audience groups, breaking changes per group, all three conjunctive decision criteria and alternatives.
- `deduplicate` State the audience grouping rule once in the release note body.
- `no-gate` Proceed without a preference interview when judgment is delegated.
