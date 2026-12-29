---
name: independent-review
description: Use when asked for independent review or after fixes, behavior or public API changes, substantial refactors or tests, or changes to CI, agent rules, specs, docs or dependencies that affect behavior. Skip mechanical edits, ordinary reviews and verification alone.
---

# Independent review

Follow the user's scope, model and round limits. As parent, use the
[round procedure](references/round.md) to review the exact target in a
fresh thread, recover interruptions and recheck earlier findings.

## Account for each finding

1. Assign stable IDs (F1, F2, ...) across rounds. Match by defect even if
   location or severity changes. Link duplicates to the original ID.
2. Check disputed claims against code, reproductions or primary sources.
   Classify each as valid, partly valid, invalid or unresolved. Ask the user
   when intended behavior is unclear.
3. Track Open, Fixed, Verified, Rejected, Deferred, Out of scope or Duplicate.
   Only independent confirmation earns Verified. Explain rejections and
   unresolved findings. For review-only requests, report and stop.

## Decide whether to continue

- After three consecutive rounds with new actionable findings, pause for
  user direction. Report recurring causes, remaining work, costs and a recommendation.
- Within authorized scope, fix confirmed P0 through P3 defects and investigate
  verification gaps. Show regression tests failing before fixes and passing
  afterward where practical. Apply clear low-risk suggestions. Report unrelated
  defects and pause before expanding scope. Reassess the design after two
  failed fixes for one defect.
- Verify revisions. Start a fresh round for substantive changes. Confirm
  equivalence after formatting, rebasing or squashing. A focused recheck
  covers only the changes examined.
- Stop after one clean review of the final implementation. Applicable checks
  must pass, fixes need independent confirmation, and no in-scope defects or
  material verification gaps may remain. Suggestions are optional.

Report the target, round count, thread links, finding IDs and dispositions,
checks and risks. Track these in conversation unless recovery requires a
checkpoint. Leave worktrees and investigation artifacts in place.
