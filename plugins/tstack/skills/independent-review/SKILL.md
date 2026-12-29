---
name: independent-review
description: Use when asked for independent review or after implementing behavior changes, fixes, public APIs, significant refactors or tests, and changes to CI, agent rules, specs, docs or dependencies that affect behavior. Skip mechanical edits, ordinary review-only requests and verification tasks.
---

# Independent review

The parent owns the task, finding IDs and final decision. Respect explicit scope,
model, round and review overrides. A request for independent review alone authorizes
assessment only. A reviewer works directly and never starts another review on its own.

## Review the requested snapshot

Follow the [round procedure](references/round.md) to pin the target, verify it,
start one fresh local reviewer and retrieve its final report. Use the same
thread for interruption recovery and focused questions. Keep initial assessment
independent. Only then resume that thread with previous findings and reproductions
when available. Report a blocked review if the required reviewer cannot run.

## Reconcile and decide

- Number each distinct finding F1, F2, … across the task. Map reviewer-local
  numbers to these IDs, preserve IDs across moves and severity changes, and
  link duplicates. Check contested claims against code, reproductions or primary
  sources. Mark each valid, invalid, partly valid or unresolved. Explain rejections
  and ask the user to resolve ambiguity about intended behavior.
- Track Open, Fixed, Verified, Rejected, Deferred, Out of scope or Duplicate.
  Reserve Verified for independent confirmation. Explain unresolved dispositions.
  For review-only requests, return the report and stop.
- Within authorized implementation scope, fix confirmed P0–P3 defects, reproduce
  them with failing then passing regression tests where practical, and investigate
  verification gaps. Apply clear low-risk suggestions. Report unrelated defects.
  Pause before substantial scope expansion. After two failed fixes for the same
  finding, reassess assumptions and design before retrying.
- Verify revisions and start a fresh round for substantive changes. Keep results
  tied to the reviewed snapshot. Recheck equivalence after formatting, rebasing or
  squashing. A focused follow-up cannot certify unrelated changes.
- Pause for user direction after three consecutive rounds with new actionable
  findings. Summarize recurring causes, remaining work, costs and a recommendation.
  Otherwise one clean independent review of the final implementation suffices.
  Require passing applicable checks, independently verified fixes and no unresolved
  in-scope defects or material verification gaps. Optional suggestions may remain.

Report the final target, round count, linked thread IDs, findings with dispositions,
checks and remaining risks. Keep the record in conversation unless recovery needs
a checkpoint. Leave worktrees and investigation artifacts in place.
