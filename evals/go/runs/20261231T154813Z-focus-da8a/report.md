# Go focus outcomes

[Cases and grading](cases.md) · [Attempts and usage](results.csv) · [Environment and hashes](environment.json) · [Skip log](skips.json)

8 prompts, one repetition per configuration and installation. Of 32 attempts, 32 completed. Invalid attempts have no scores. Every active model and installation cell has at most one verified observation per criterion. Treat differences as directional.

| Low effort | Installation | Completed | All active criteria passed | Passed | Failed | Skipped | Unverified¹ | Median input | Median output |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| gpt-6.2-sol | baseline | 8 | 0 | 22 | 16 | 0 | 0 | 34572.0 | 195.5 |
| gpt-6.2-sol | candidate | 8 | 6 | 36 | 2 | 0 | 0 | 55734.0 | 359.5 |
| gpt-6.3-astra | baseline | 8 | 1 | 25 | 13 | 0 | 0 | 28565.0 | 173.5 |
| gpt-6.3-astra | candidate | 8 | 8 | 38 | 0 | 0 | 0 | 41846.5 | 335.5 |

¹ Among completed attempts. Median token counts are observed whole-session usage including tool interactions and cached inputs, separate from static instruction estimates. Blank settings in the CSV mean the CLI did not expose actual values. See the requested settings and session IDs.

## Method

Sol ran before Astra. Each task had a private Bubblewrap home, fresh Git fixture, temporary writable overlays on offline Go caches and a read-only configuration. Bundled skills were disabled. The baseline installed nothing. Installed packages were verified against their staged trees. The archive, host profile and grading material were hidden. The Go toolchain was 1.27.5 on linux/arm64. The parent reviewed responses and resulting changes without installation labels. Code tasks also ran independent package tests. Reports of injected faults are self-reported evidence. These natural prompts measure end-to-end outcomes, including discovery. They cannot establish whether a particular guide loaded.

## Matched outcomes

[All pairs](pairs.csv). Gain means the candidate passed where the reference failed. Loss means the reverse. Only pairs with two verified verdicts enter the comparison.

| Model | Reference | Verified pairs | Gains | Losses | Net |
| --- | --- | ---: | ---: | ---: | ---: |
| gpt-6.2-sol | baseline | 38 | 14 | 0 | +14 |
| gpt-6.3-astra | baseline | 38 | 13 | 0 | +13 |

## Staged checks

- [Static checks for Go 0.4.0](static-1.md)

## Coverage gaps

- gpt-6.2-sol, baseline. Missing tasks: none. Unverified criteria in completed attempts: none.
- gpt-6.2-sol, candidate. Missing tasks: none. Unverified criteria in completed attempts: none.
- gpt-6.3-astra, baseline. Missing tasks: none. Unverified criteria in completed attempts: none.
- gpt-6.3-astra, candidate. Missing tasks: none. Unverified criteria in completed attempts: none.

## What changed

The main skill now names the three preferred abbreviations, directs test renames to the testing guide and asks for the specific failure assertion. Diagnosis includes the smallest repair even without permission to edit. Diff-only performance advice gives workloads and metrics. The references emphasize missing fault evidence, expected HTTP shutdown and unstable sorting.

The revised candidate gained 14 criteria on Sol and 13 on Astra. Both identified the assertion when rewriting validation tests. Sol still omitted a concrete additional fault in the evidence-only task and did not explicitly name unstable sorting. These targeted results are directional. Use the independent [full revision comparison](../20261231T155034Z-compare-3002/report.md) for all 41 tasks.

[Evidence](evidence.jsonl) · [History](history.csv) · [Method](../20261231T152529Z-prune-e851/method.md)
