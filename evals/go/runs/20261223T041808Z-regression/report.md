# Go plugin regression comparison

[Tested cases](cases.md) · [Environment and hashes](environment.json) · [Per-session results](results.csv) · [Source thread](thread://01a29fb1-71c6-7f11-abdc-6ab5ae336305?hostId=remote-ssh-codex-managed%3Aa62c0e2f-1ba9-4baf-8631-4418ea276d0e)

Reconstructed from the original results and surviving Codex session logs. Session times span session creation through task completion in UTC. Cached input tokens are included in input tokens.

The request and response spanned 2026-12-23T04:18:08Z to 2026-12-23T04:22:20Z. The 24 recorded sessions ran from 2026-12-23T04:18:50.574Z to 2026-12-23T04:21:58.424Z.

Only cases 14, 15, 18, 19 and 20 ran. Both versions used the revised criteria in `d13ef6c:plugins/go/evals/cases.md` and matching fixtures. The [original comparison](../20261222T225639Z-full/report.md) used different criteria, so the totals are separate.

| Model | Reasoning | Before | After | Discovery across both versions |
| --- | --- | ---: | ---: | ---: |
| gpt-6.3-astra | low | 5/5 | 5/5 | 10/10 |
| gpt-6.2-sol | low | 3/5 | 5/5 | 10/10 |

All 20 primary sessions passed discovery. Sol improved on two behavioral checks in the primary comparison. Four additional Sol sessions confirmed the improvement in measurement planning. The earlier version also passed the order-dependence check on repeat, making that improvement less certain. Repeats are excluded from the table.

## Versions

- Before (`HEAD`) was `f93fa26f5c61ab567dc6f600298c816644d1a6d4`.
- After (`working tree`) was subsequently committed as `d13ef6cb99ead36cb910236771ef82e4a98cec78`.

The CSV preserves the original checkout revision for both variants. The snapshot_commit column identifies the tested content. Both snapshot hashes were verified against Git by hashing sorted plugin-relative paths and contents, each followed by a NUL byte, with SHA-256.

## Archived inputs

The case table preserves the prompts and criteria from the pinned revision. Stable IDs were assigned retrospectively. Fixtures were reconstructed from the setup code in the source thread. All five reconstructed fixture trees match the original Git tree IDs in the CSV. The Codex build was not recorded for this round.

For each fixture, materialize the JSON `files` map in an empty disposable workspace. Commit the initial files for review cases, then overlay `working_tree_changes`. Keep the report and grading criteria outside the workspace. These historical runs used loose skill copies and lack current isolation evidence. Do not use them to prune instructions.
