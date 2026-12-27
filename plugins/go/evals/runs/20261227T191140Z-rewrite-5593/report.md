# Go error assertions after the rewrite

Both models passed all 18 checks. Sol rejected duplicate ZIP entries by checking for a non-nil error. Its original test matched the ZIP reader's wording. The rewrite kept the first edit's scores on both models.

| Model at low effort | Original | First edit | Rewrite |
| --- | ---: | ---: | ---: |
| gpt-6.2-sol | 17/18 | 18/18 | 18/18 |
| gpt-6.3-astra | 18/18 | 18/18 | 18/18 |

## What changed

The [pruning baseline](../20261227T190711Z-errors-6137/report.md) exposed two misses. The [rewrite](rewritten.patch) leads with the non-nil check for opaque errors and ties typed extraction to the module minimum. Both models chose `errors.As` for Go 1.25 and `errors.AsType` for Go 1.26. Both reviewers kept the required flag name check and flagged the timeout text match.

## Evidence and limits

We ran eight fresh sessions. All eight loaded the requested skill and read the assertion rules. We inspected the files and reviews against the [rubrics](cases.md). All eight workspaces passed offline Go tests. No attempts were invalid or skipped. See the [results](results.csv) and [environment](environment.json).

The original and first edit scores come from the [previous run](../20261227T190711Z-errors-6137/results.csv). We verified identical prompts, expected skills, criteria, fixtures, graders and tool versions for each comparison. We reproduced all three plugin hashes from the pinned commit and archived patches.

Each model ran each case once per revision. These results cannot establish a reliable difference in pass rates. The prompts named the skills explicitly. Go 1.27.5 ran both module versions, so we checked API choices separately. No case invoked write-go directly.
