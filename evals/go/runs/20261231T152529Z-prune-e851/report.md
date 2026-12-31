# Go prune outcomes

[Cases and grading](cases.md) · [Attempts and usage](results.csv) · [Environment and hashes](environment.json) · [Skip log](skips.json)

41 prompts, one repetition per configuration and installation. Of 90 attempts, 82 completed. Invalid attempts have no scores. Every active model and installation cell has at most one verified observation per criterion. Treat differences as directional.

| Low effort | Installation | Completed | All active criteria passed | Passed | Failed | Skipped | Unverified¹ | Median input | Median output |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| gpt-6.2-sol | baseline | 41 | 16 | 135 | 43 | 0 | 0 | 34196 | 202 |
| gpt-6.3-astra | baseline | 41 | 36 | 129 | 6 | 43 | 0 | 28614 | 202 |

¹ Among completed attempts. Median token counts are observed whole-session usage including tool interactions and cached inputs, separate from static instruction estimates. Blank settings in the CSV mean the CLI did not expose actual values. See the requested settings and session IDs.

## Method

Sol ran before Astra. Each task had a private Bubblewrap home, fresh Git fixture, temporary writable overlays on offline Go caches and a read-only configuration. Bundled skills were disabled. The baseline installed nothing. Installed packages were verified against their staged trees. The archive, host profile and grading material were hidden. The Go toolchain was 1.27.5 on linux/arm64. The parent reviewed responses and resulting changes without installation labels. Code tasks also ran independent package tests. Reports of injected faults are self-reported evidence. These natural prompts measure end-to-end outcomes, including discovery. They cannot establish whether a particular guide loaded.

## Pruning rule

After a verified Sol failure the matching criterion was skipped on Astra. Independent criteria continued. Passing both once supports pruning only the tested reminder. See [decisions](decisions.md).

## Coverage gaps

- gpt-6.2-sol, baseline. Missing tasks: none. Unverified criteria in completed attempts: none.
- gpt-6.3-astra, baseline. Missing tasks: none. Unverified criteria in completed attempts: none.

[Method and limitations](method.md) · [Responses and workspace changes](evidence.jsonl) · [Prior input coverage](history.csv)

One [earlier launch](../20261231T152349Z-prune-c22c/report.md) ended before inference. No evidence from that attempt was used. Skips in the Astra row mean it had fewer opportunities to fail. Do not rank the models by these pruning totals.
