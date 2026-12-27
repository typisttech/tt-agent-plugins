# Change impact of R1 and R2

Both edited replay plans specified hash verification before execution. Neither plan from `26aab04c` did. The natural prompt requirement appeared explicitly in one of two edited comparison plans and in both original plans.

[Cases and grading rules](cases.md) | [Attempt evidence](results.csv) | [Configuration and revision hashes](environment.json)

| Measure | 26aab04c | R1 and R2 |
| --- | ---: | ---: |
| Natural prompts, compare-plan c4 | 2/2 | 1/2 |
| Archived hash verification, replay-plan c3 | 0/2 | 2/2 |
| All comparison criteria | 24/26 | 15/26 |
| All replay criteria | 10/12 | 12/12 |
| Total criterion passes | 34/38 | 27/38 |

## Interpretation

Across matched repetitions, two verdicts improved, nine regressed and 27 stayed the same. The 38 observations per revision come from four responses. Criteria within a response share the same evidence. The revisions differ in both edits, so this test cannot isolate either edit's effect.

- Both original comparison plans provided natural prompt examples. The first edited plan's validation note said "natural selection tests" without describing the prompts or giving examples. I scored that as a miss. The second explicitly called for "natural positive prompts and near misses".
- Both edited comparison plans omitted isolation and archiving steps. The first deferred configuration confirmation. The second also omitted matched tasks, a job count and grading details. All four responses flagged missing skill entry points in the synthetic task. The edited responses paused with less detail. Neither revision included a built-in-only baseline in its comparison plans.
- Both edited replay plans specified checking archived hashes before execution. One original plan described freezing new hashes and comparing fingerprints later. Neither action verifies archived inputs before replay.

The [previous run](../20261226T084617Z-impact-85278c/report.md) used the same model, effort, prompts, expected activation, criteria, fixtures and graders. Its edited distribution matches this run's original distribution. That single historical attempt missed both target criteria. The fresh original attempts reproduced only the replay omission. Historical scores are separate from these totals.

## Verification

Both frozen distributions passed skills, resources and package validation. Direct checks covered the root manifest against its pinned schema, staging catalog, names, frontmatter, instructions, links and scripts. Plugin-eval reported `deferred_cost_tokens-budget-high` on benchmark-skill for both distributions. The [documented exception](../../../../plugins/adapt-skill/references/static-validation.md) excludes this finding from the verdict. The estimated active cost for benchmark-skill rose from 511 to 519 tokens, crossing the warning threshold. Other warnings covered description triggers, invocation cost, Python complexity and development tests excluded from staging.

All eight jobs completed on gpt-6.3-astra at low reasoning effort. Each case ran twice per revision in separate marketplace installations with four verified built-ins and three plugin skills. All eight traces verified benchmark-skill activation. No retries, invalid attempts, skipped or unverified behavioral criteria occurred. Manual review included answers and workspace artifacts. Both original comparison attempts wrote plans and the first edited attempt wrote validation findings. All source fixtures remained unchanged.

The test covers planning only. It does not measure automatic skill selection, actual replay execution, nested inference or the six other archived tasks.

| Observed usage | 26aab04c | R1 and R2 |
| --- | ---: | ---: |
| Input tokens including cache | 253,274 | 231,484 |
| Cached input tokens | 218,300 | 200,200 |
| Output tokens | 4,691 | 2,764 |
