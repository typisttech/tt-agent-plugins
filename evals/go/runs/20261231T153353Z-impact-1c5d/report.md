# Go impact outcomes

[Cases and grading](cases.md) · [Attempts and usage](results.csv) · [Environment and hashes](environment.json) · [Skip log](skips.json)

41 prompts, one repetition per configuration and installation. Of 204 attempts, 164 completed. Invalid attempts have no scores. Every active model and installation cell has at most one verified observation per criterion. Treat differences as directional.

| Low effort | Installation | Completed | All active criteria passed | Passed | Failed | Skipped | Unverified¹ | Median input | Median output |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| gpt-6.2-sol | baseline | 41 | 17 | 135 | 43 | 0 | 0 | 34318 | 209 |
| gpt-6.2-sol | candidate | 41 | 33 | 164 | 14 | 0 | 0 | 50178 | 333 |
| gpt-6.3-astra | baseline | 41 | 24 | 147 | 31 | 0 | 0 | 28435 | 205 |
| gpt-6.3-astra | candidate | 41 | 39 | 176 | 2 | 0 | 0 | 31653 | 319 |

¹ Among completed attempts. Median token counts are observed whole-session usage including tool interactions and cached inputs, separate from static instruction estimates. Blank settings in the CSV mean the CLI did not expose actual values. See the requested settings and session IDs.

## Method

Sol ran before Astra. Each task had a private Bubblewrap home, fresh Git fixture, temporary writable overlays on offline Go caches and a read-only configuration. Bundled skills were disabled. The baseline installed nothing. Installed packages were verified against their staged trees. The archive, host profile and grading material were hidden. The Go toolchain was 1.27.5 on linux/arm64. The parent reviewed responses and resulting changes without installation labels. Code tasks also ran independent package tests. Reports of injected faults are self-reported evidence. These natural prompts measure end-to-end outcomes, including discovery. They cannot establish whether a particular guide loaded.

## Matched outcomes

[All pairs](pairs.csv). Gain means the candidate passed where the reference failed. Loss means the reverse. Only pairs with two verified verdicts enter the comparison.

| Model | Reference | Verified pairs | Gains | Losses | Net |
| --- | --- | ---: | ---: | ---: | ---: |
| gpt-6.2-sol | baseline | 178 | 30 | 1 | +29 |
| gpt-6.3-astra | baseline | 178 | 29 | 0 | +29 |

## Staged checks

- [Static checks for Go 0.4.0](static-1.md)

## Coverage gaps

- gpt-6.2-sol, baseline. Missing tasks: none. Unverified criteria in completed attempts: none.
- gpt-6.2-sol, candidate. Missing tasks: none. Unverified criteria in completed attempts: none.
- gpt-6.3-astra, baseline. Missing tasks: none. Unverified criteria in completed attempts: none.
- gpt-6.3-astra, candidate. Missing tasks: none. Unverified criteria in completed attempts: none.

## Interpretation

The first compact candidate gained 29 criteria per model over no installation. Both models isolated missing-ID validation and reported fault injection, yet neither named the failing assertion for that rewrite. Sol missed preferred short locals and ordinary top-level test names, and omitted the proposed remedy in a diagnosis. The only paired loss concerned expected HTTP closure. The response described unexpected serving errors but did not name ErrServerClosed.

The [focused follow-up](../20261231T154813Z-focus-da8a/report.md) tests revised wording for these gaps. Reconstruct the initial candidate by decoding the [JSON string](candidate.patch.json) and applying the resulting patch to c3bb7db. See [method](../20261231T152529Z-prune-e851/method.md) and [input comparison](history.csv).

The 40 invalid attempts comprise five incomplete CLI executions and 35 pre-inference installation checks. [Recovery](../20261231T154516Z-recovery-79f6/report.md) repeated only missing jobs with identical installation and case hashes. The results CSV combines both sets. [Initial evidence](evidence.jsonl) and [recovery evidence](../20261231T154516Z-recovery-79f6/evidence.jsonl) retain responses and workspace changes.
