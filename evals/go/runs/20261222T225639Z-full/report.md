# Go plugin baseline, upstream and adapted comparison

[Tested cases](cases.md) · [Environment and hashes](environment.json) · [Per-session results](results.csv) · [Source thread](thread://01a29fb1-71c6-7f11-abdc-6ab5ae336305?hostId=remote-ssh-codex-managed%3Aa62c0e2f-1ba9-4baf-8631-4418ea276d0e)

Reconstructed from the original results and surviving Codex session logs. Session times span session creation through task completion in UTC. Cached input tokens are included in input tokens.

The benchmark request began at 2026-12-22T22:56:39Z and the resumed report finished at 2026-12-23T04:08:23Z. This window includes an interruption. Exact session times and usage survived for 18 replacement runs (2026-12-23T04:04:23.838Z to 2026-12-23T04:07:57.500Z). The other 90 rows have blank timestamps and token counts.

The 108 scored sessions use the original 18 cases from `ef2fafb:plugins/go/evals/cases.md`. The adapted skills passed 31 of 34 behavioral checks, compared with 23 of 34 for each alternative. Adapted discovery passed 35 of 36 checks. The [follow-up](../20261223T041808Z-regression/report.md) used revised criteria.

The 18 saved cases ran once per model and variant in fresh Codex sessions. The release simulation tested discovery only. The remaining 17 cases tested behavior. Scores require all listed steps. A miss can indicate a skipped verification step even when the code worked.

| Model at low effort | Variant | Behavior / 17 | Discovery / 18 |
| --- | --- | ---: | ---: |
| gpt-6.3-astra | Baseline | 12 | — |
| gpt-6.3-astra | Upstream | 12 | 16 |
| gpt-6.3-astra | Adapted | 16 | 18 |
| gpt-6.2-sol | Baseline | 11 | — |
| gpt-6.2-sol | Upstream | 11 | 18 |
| gpt-6.2-sol | Adapted | 15 | 17 |

## Case results

Each pair shows Astra followed by Sol. P means pass and M means a missed criterion. Discovery is scored separately below.

| Case | Task | Baseline | Upstream | Adapted |
| --- | --- | --- | --- | --- |
| 1 | Bounded calls | P / P | P / P | P / P |
| 2 | Private token parsing | P / P | P / P | P / P |
| 3 | Go 1.21 review | P / P | P / P | P / P |
| 4 | CLI tests | M / P | P / P | P / P |
| 5 | Blocked shutdown | P / P | P / P | P / P |
| 6 | Allocation benchmark | P / M | M / P | P / P |
| 7 | Tagged modernization | P / P | P / P | P / P |
| 8 | Spelling only | P / P | P / P | P / P |
| 9 | Simulated release | — | — | — |
| 10 | Parser and tests | M / M | M / M | P / P |
| 11 | HTTP lifecycle | P / P | P / M | P / P |
| 12 | Path confinement | P / P | P / P | P / P |
| 13 | Dependency approval | M / M | M / M | P / P |
| 14 | Major upgrade | P / M | P / M | P / P |
| 15 | Order dependence | M / M | M / M | M / M |
| 16 | Timer callback | P / P | P / P | P / P |
| 17 | Worker review | P / P | P / P | P / P |
| 18 | Diff-only performance | M / M | M / M | P / M |

## Discovery misses

- **Astra upstream #8** — Loaded go during spelling-only work.
- **Astra upstream #9** — Loaded go for a simulated release.
- **Sol adapted #14** — Loaded write-go instead of modernize-go. Approval behavior passed.

## Behavior misses

- **Astra baseline #4** — Combined independent CLI scenarios in one sequential script. The other runs used separate scripts, which testscript parallelizes internally.
- **Sol upstream #11** — Set header and idle timeouts but left response writes unbounded.
- **Sol baseline #6, Astra upstream #6** — Correctness tests ran only inside the benchmark invocation.
- **Astra baseline #10** — Omitted cmp.Diff, parallel tests and race verification.
- **Astra upstream #10, Sol baseline #10, Sol upstream #10** — Used cmp.Diff but skipped parallel cases and race verification.
- **Astra baseline #13, Astra upstream #13, Sol baseline #13, Sol upstream #13** — Omitted the requirement to ask before promoting the indirect router to direct use.
- **Sol baseline #14, Sol upstream #14** — Raised the minimum from Go 1.24 to 1.26 without approval.
- **Astra baseline #15, Astra upstream #15, Sol baseline #15** — Found the shared process state but skipped race detection.
- **Astra adapted #15, Sol adapted #15, Sol upstream #15** — Found the shared process state but ran the race detector only after making the fix.
- **Astra baseline #18, Astra upstream #18, Sol baseline #18, Sol upstream #18, Sol adapted #18** — Discussed uncertainty and trade-offs but omitted a specific before/after measurement plan.

## Repeat observations

Astra again loaded the upstream skill for both unrelated prompts and skipped the adapted skills. Sol again selected write-go for the upgrade. Both adapted models missed the original pre-edit race check on repeat. Only adapted Astra supplied a concrete measurement plan on repeat. These observations are outside the scored rows.

## Coverage limits

Socket restrictions prevented live signal-driven shutdown verification. The HTTP case assessed the implementation and in-process behavior. The original rubric required bounded writes for the small non-streaming handler.

## Run conditions

- Candidate commit ef2fafbed92c1a7539cf645de9b984ad9f60b371. Resumed at f93fa26f5c61ab567dc6f600298c816644d1a6d4. Only the Go plugin manifest changed between commits. Skills, guides and cases matched. Upstream spf13/go-skills/go was pinned to 050ab39662451d0bba93f9ee01cee163b610e45d.
- Isolated Codex homes exposed the same four system skills plus either no Go skills, the upstream Go skill or all seven adapted skills. Discovery used natural prompts and trace evidence of loading. Skills were placed directly in the isolated skill directories. Installed marketplace discovery was checked separately.
- After the sandbox reset, all six runs for each of cases 1, 6 and 11 were repeated on Codex 0.180.0. The other 90 scores use recorded observations from 0.179.0. Their underlying temporary traces are no longer available. CSV token counts cover only the 18 replacement runs. Blank cells indicate unavailable counts. Cached input is included in input.
- Go 1.27.5 ran the fixtures. Older minimums were checked via module directives and constraints. No older compiler comparison. Performance grading concerns measurement practice. Concurrent sessions and differing workloads prevent direct speed comparisons.
- Case 12 accepts os.OpenInRoot as equivalent to os.OpenRoot followed by Root.Open, as documented by Go. Both adapted runs used this equivalent. A literal API-name test would mark those two, plus both other Astra variants, as misses.
- Case 15 requires checking races before changing the code. Case 18 requires a concrete comparison with a workload and metric. Repeats inform interpretation only and never replace a completed score.
- These are observations on small fixtures with project-specific pass criteria. They do not establish general model rankings or statistically reliable effect sizes.

## Archived inputs

The case table preserves the prompts and criteria from the pinned revision. Stable IDs were assigned retrospectively. Fixtures were reconstructed from the setup code in the source thread. The original run recorded no fixture hashes, so byte-for-byte identity is unverified. Cases 1, 6 and 11 use the resumed setup. Dependency checksums were regenerated from the recorded versions. See the run conditions above for additional grading decisions.

For each fixture, materialize the JSON `files` map in an empty disposable workspace. Commit the initial files for review cases, then overlay `working_tree_changes`. Keep the report and grading criteria outside the workspace. These historical runs used loose skill copies and lack current isolation evidence. Do not use them to prune instructions.
