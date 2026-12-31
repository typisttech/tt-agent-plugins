# Go retest outcomes

[Cases and grading](cases.md) · [Attempts and usage](results.csv) · [Environment and hashes](environment.json) · [Skip log](skips.json)

6 prompts, one repetition per configuration and installation. Of 12 attempts, 12 completed. Invalid attempts have no scores. Every active model and installation cell has at most one verified observation per criterion. Treat differences as directional.

| Low effort | Installation | Completed | All active criteria passed | Passed | Failed | Skipped | Unverified¹ | Median input | Median output |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| gpt-6.2-sol | candidate | 6 | 2 | 22 | 5 | 0 | 0 | 36589.5 | 273.5 |
| gpt-6.2-sol | v040 | 6 | 3 | 24 | 3 | 0 | 0 | 49372.5 | 329.5 |

¹ Among completed attempts. Median token counts are observed whole-session usage including tool interactions and cached inputs, separate from static instruction estimates. Blank settings in the CSV mean the CLI did not expose actual values. See the requested settings and session IDs.

## Method

Only Sol Low ran. Each task had a private Bubblewrap home, fresh Git fixture, temporary writable overlays on offline Go caches and a read-only configuration. Bundled skills were disabled. Installed packages were verified against their staged trees. The archive, host profile and grading material were hidden. The Go toolchain was 1.27.5 on linux/arm64. The parent reviewed responses and resulting changes without installation labels. Code tasks also ran independent package tests. Reports of injected faults are self-reported evidence. These natural prompts measure end-to-end outcomes, including discovery. They cannot establish whether a particular guide loaded.

## Matched outcomes

[All pairs](pairs.csv). Gain means the candidate passed where the reference failed. Loss means the reverse. Only pairs with two verified verdicts enter the comparison.

| Model | Reference | Verified pairs | Gains | Losses | Net |
| --- | --- | ---: | ---: | ---: | ---: |
| gpt-6.2-sol | v040 | 27 | 0 | 2 | -2 |

## Staged checks

- [Original draft](static-0.md)
- [Compact candidate](static-1.md)

## Coverage gaps

- gpt-6.2-sol, candidate. Missing tasks: none. Unverified criteria in completed attempts: none.
- gpt-6.2-sol, v040. Missing tasks: none. Unverified criteria in completed attempts: none.

## Selection and outcome

Repeat the six cases where the compact candidate missed a criterion on Sol in the [full comparison](../20261231T155034Z-compare-3002/report.md). Both installations and all six inputs matched their earlier hashes. See [history](history.csv) and [evidence](evidence.jsonl). Keep these selected observations separate from the full totals.

Both installations upgraded to the compatible v2 release and identified the unstable sort. Both omitted the explicit timer drain hazard, ErrServerClosed and the request for a missing-name fault. Only the original draft proposed a benchmark workload with time and allocation metrics. The candidate again explained uncertainty but omitted that proposal. Its Optimize section already asks for both. Retain the instruction and record this as an unresolved reliability issue for short performance answers.
