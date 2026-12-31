# Go skill version comparison

[Cases and grading](cases.md) · [Attempts and usage](results.csv) · [Environment and hashes](environment.json) · [Skip log](skips.json)

41 prompts, one repetition per configuration and installation. Of 251 attempts, 246 completed. Invalid attempts have no scores. Every active model and installation cell has at most one verified observation per criterion. Treat differences as directional.

| Low effort | Installation | Completed | All active criteria passed | Passed | Failed | Skipped | Unverified¹ | Median input | Median output |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| gpt-6.2-sol | candidate | 41 | 35 | 170 | 8 | 0 | 0 | 49001 | 331 |
| gpt-6.2-sol | v030 | 41 | 32 | 162 | 16 | 0 | 0 | 53369 | 353 |
| gpt-6.2-sol | v040 | 41 | 35 | 172 | 6 | 0 | 0 | 49267 | 339 |
| gpt-6.3-astra | candidate | 41 | 41 | 178 | 0 | 0 | 0 | 41081 | 316 |
| gpt-6.3-astra | v030 | 41 | 36 | 169 | 9 | 0 | 0 | 42291 | 325 |
| gpt-6.3-astra | v040 | 41 | 38 | 175 | 3 | 0 | 0 | 31602 | 310 |

¹ Among completed attempts. Median token counts are observed whole-session usage including tool interactions and cached inputs, separate from static instruction estimates. Blank settings in the CSV mean the CLI did not expose actual values. See the requested settings and session IDs.

## Method

Sol ran before Astra. Each task had a private Bubblewrap home, fresh Git fixture, temporary writable overlays on offline Go caches and a read-only configuration. Bundled skills were disabled. Installed packages were verified against their staged trees. The archive, host profile and grading material were hidden. The Go toolchain was 1.27.5 on linux/arm64. The parent reviewed responses and resulting changes without installation labels. Code tasks also ran independent package tests. Reports of injected faults are self-reported evidence. These natural prompts measure end-to-end outcomes, including discovery. They cannot establish whether a particular guide loaded.

## Matched outcomes

[All pairs](pairs.csv). Gain means the candidate passed where the reference failed. Loss means the reverse. Only pairs with two verified verdicts enter the comparison.

| Model | Reference | Verified pairs | Gains | Losses | Net |
| --- | --- | ---: | ---: | ---: | ---: |
| gpt-6.2-sol | v030 | 178 | 15 | 7 | +8 |
| gpt-6.2-sol | v040 | 178 | 3 | 5 | -2 |
| gpt-6.3-astra | v030 | 178 | 9 | 0 | +9 |
| gpt-6.3-astra | v040 | 178 | 3 | 0 | +3 |

## Staged checks

- [Original draft](static-0.md)
- [Static checks for Go 0.3.0](static-1.md)
- [Compact candidate](static-2.md)

## Coverage gaps

- gpt-6.2-sol, candidate. Missing tasks: none. Unverified criteria in completed attempts: none.
- gpt-6.2-sol, v030. Missing tasks: none. Unverified criteria in completed attempts: none.
- gpt-6.2-sol, v040. Missing tasks: none. Unverified criteria in completed attempts: none.
- gpt-6.3-astra, candidate. Missing tasks: none. Unverified criteria in completed attempts: none.
- gpt-6.3-astra, v030. Missing tasks: none. Unverified criteria in completed attempts: none.
- gpt-6.3-astra, v040. Missing tasks: none. Unverified criteria in completed attempts: none.

## Decision

Keep the compact version. It passed 348 of 356 criteria across the two models, up from 331 for the previous release and 347 for the original draft. These totals count individual criteria. Perfect tasks rose from 68 to 76 of 82 against the release. The one-point difference against the draft is too small to establish a quality advantage.

| Installation | Invocation | References | Combined estimate |
| --- | ---: | ---: | ---: |
| [v030, previous release](https://github.com/typisttech/tt-agent-plugins/tree/d723e7f5ee60fb90f9283a2c6bd00f6714083dea/plugins/go) | 867 | 5,438 | 6,305 |
| [v040, original draft](https://github.com/typisttech/tt-agent-plugins/tree/c3bb7db17de31be861732dfe9ea1bd2b7d108094/plugins/go) | 894 | 5,833 | 6,727 |
| [Candidate](../../../../plugins/go/skills/go/SKILL.md) | 736 | 3,783 | 4,519 |

The estimated instruction library shrank 32.8% against the draft and 28.3% against the release. Trigger metadata is reported separately. Both models used less median session input than with the release. Against the draft, Sol used slightly less and Astra used more. Shortening the library does not guarantee cheaper sessions. Only the plugin README changed after freezing the candidate. The skill files match byte for byte.

Both models gained the same three criteria against the original draft. They gave a remedy for a blocked receive, reported the modernization preview and identified the failing assertion for a rewritten validation test. Both used srv, src and dst where appropriate and honored explicit longer names. The previous release missed all three preferred abbreviations on both models.

Sol lost five criteria against the draft. It omitted a benchmark workload and metrics, left out ErrServerClosed and asked for approval instead of selecting the newest compatible major release and updating the caller. The other three misses concerned unstable sorting, the risk of a blocking timer drain and requesting an additional missing-name fault. Astra passed all 178. The candidate retains explicit instructions for each of these topics.

## Study record

Start with the [method](../20261231T152529Z-prune-e851/method.md) and [pruning decisions](../20261231T152529Z-prune-e851/decisions.md). The [initial impact test](../20261231T153353Z-impact-1c5d/report.md) compared a first cut against no installation. A [focused check](../20261231T154813Z-focus-da8a/report.md) covered the subsequent refinements. This comparison used fresh sessions for all three installations. Five incomplete executions were replaced. See [attempt evidence](evidence.jsonl), [retries](retries.csv) and [input comparisons](history.csv).

A [targeted repeat](../20261231T161057Z-retest-d018/report.md) of all six imperfect Sol tasks found a repeatable gap on short performance answers. Both versions upgraded successfully on the repeat. Keep the compact wording for the savings and gains on test rewrites and naming. Check performance advice again in future evaluations.

Across the study, 536 scored sessions, 19 invalid executions and three isolation controls comprise 558 launches counted against the 600-job allowance before independent review. An additional 35 installation checks failed before inference. The initial [prune](../20261231T152349Z-prune-c22c/report.md), [impact](../20261231T153344Z-impact-7b93/report.md) and [retest](../20261231T161046Z-retest-4fc3/report.md) setup records explain the interruptions.
