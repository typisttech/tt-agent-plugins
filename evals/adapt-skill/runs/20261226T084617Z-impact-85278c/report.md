# Change impact of pruning the three skills

The pruned revision passed 60 of 67 criteria. Revision `23f43e6` passed 59. Three verdicts improved, two regressed and 62 stayed the same. All five differences occurred in benchmark planning. Each task ran once per revision, so the results cannot distinguish the effect of the edits from normal response variation.

[Cases and rubrics](cases.md) | [Verdicts and evidence](results.csv) | [Frozen revision hashes and preflight checks](environment.json)

| Task | Before | After |
| --- | ---: | ---: |
| Adaptation with missing model settings | 7/8 | 7/8 |
| Ordinary use | 4/4 | 4/4 |
| Adaptation proposal | 9/10 | 9/10 |
| Mixed baseline evidence | 13/13 | 13/13 |
| Unavailable runner | 7/7 | 7/7 |
| Upstream comparison plan | 7/13 | 9/13 |
| Replay plan | 6/6 | 5/6 |
| Failed link check | 6/6 | 6/6 |

## What changed

- In [compare-plan](cases.md#compare-plan), the pruned revision estimated 26 jobs, asked for separate confirmation of the model and effort, and described independent grading. The earlier revision mentioned future confirmation without requesting it. These were gains on c9, c10 and c12.
- On compare-plan c4, only the earlier revision specified natural requests for skill selection. Both included near misses and separated selection from task success.
- On [replay-plan](cases.md#replay-plan) c3, only the earlier revision specified verification against recorded hashes. The pruned revision described matching inputs for historical comparison but omitted the replay integrity check.

Both requirements remain in the [selection test](../../../../plugins/adapt-skill/skills/benchmark-skill/SKILL.md) and [replay procedure](../../../../plugins/adapt-skill/skills/benchmark-skill/references/benchmark.md). The regressions concern what the responses said. Neither task ran a nested benchmark.

## Shared limitations

Both revisions omitted trade-offs in preference questions and explicit assumptions for delegated preferences. Both comparison plans omitted a built-in-only baseline, a concrete isolation plan and archiving. The baseline criterion measures coverage beyond a direct two-variant comparison. Both plans paused over the synthetic files named source.md and asked before staging them as skills. This limited the plans. The two installed plugin revisions passed validation.

## Verification and usage

All 16 fresh attempts ran on `gpt-6.3-astra` at low effort. No retries, invalid attempts, skips or unverified behavioral verdicts occurred. Each isolated installation exposed four runtime built-ins and the three pinned plugin skills. All 16 traces confirmed activation of the requested skill. All task workspaces remained clean. Manual grading used the frozen rubrics, responses and workspace state.

The [earlier baseline](../20261226T083856Z-prune-e399d8/report.md) supplied the eight tasks. Criteria, fixture hashes and grader hashes matched. Explicit invocation changed the prompt and expected activation, so the baseline scores are excluded from the paired comparison. Automatic selection, multi-turn follow-through and live nested execution remain untested.

Both staged distributions passed static validation. The documented [exception](../../../../plugins/adapt-skill/references/static-validation.md) excludes plugin-eval's deferred_cost_tokens-budget-high finding on benchmark-skill. Warnings covered trigger wording, estimated invocation cost, Python complexity and development tests excluded from staged distributions.

| Measured tokens | Before | After |
| --- | ---: | ---: |
| Input including cached input | 366,781 | 333,740 |
| Cached input | 329,177 | 288,482 |
| Output | 4,393 | 4,488 |

Tool calls and caching differed across sessions. These totals cannot isolate savings attributable to shorter instructions.
