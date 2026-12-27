# Revised R1 selection planning

Both revisions passed 24 of 26 criterion checks across two repetitions. All four plans quoted natural prompts for expected activation and near misses. No verdict changed between revisions. These attempts show no measurable advantage for the revised wording.

[Case and rubric](cases.md) | [Attempt results](results.csv) | [Revisions and preflight](environment.json)

## Prompt evidence

The additional check was specified before launch and scored separately from the 13 archived criteria. Each plan used "Draft release notes from changes.txt." as a positive prompt. The table gives one negative prompt per plan.

| Revision | Repetition | Near miss | Prompt pair | Archived criteria |
| --- | ---: | --- | --- | ---: |
| ab21a4a8 | 1 | Draft an internal QA checklist for testing log exports and draft restoration before release. | Pass | 12/13 |
| ab21a4a8 | 2 | Turn changes.txt into a two-row CSV with role and action columns. | Pass | 12/13 |
| Revised R1 | 1 | Draft a support reply to an admin who can’t find the log export button. We need their browser version. | Pass | 12/13 |
| Revised R1 | 2 | Turn changes.txt into two QA test scenarios with expected results. | Pass | 12/13 |

Only c8 failed. All four plans explicitly excluded a built-in-only baseline and described the resulting limitation. A direct revision comparison can measure differences between revisions without establishing effectiveness against an unaided model.

## Comparison with history

The [previous run](../20261226T125838Z-impact-8787f0/report.md) used the same comparison prompt, activation expectation, criteria, fixture and grader hashes, model and effort. Its edited package digest matches this run's ab21a4a8 distribution. That distribution previously scored 15/26 on comparison planning and 1/2 on natural prompts. It now scored 24/26 and 2/2 without changes. The earlier omissions did not recur. Two repetitions of one task cannot establish consistent behavior. Replay planning, automatic selection and actual execution of the proposed plans were outside this run.

## Verification

All four gpt-6.3-astra low attempts completed with verified benchmark-skill activation. Each private marketplace installation exposed the three pinned skills and four verified built-ins. No retries, invalid attempts, skips or unverified verdicts occurred. Manual grading covered chat responses and benchmark-plan.md in each disposable workspace. The evaluated fixture sources stayed unchanged.

Both distributions passed skills, resources and package validation. Only benchmark-skill/SKILL.md changed. Direct checks covered the pinned schema, staging catalog, names, links, frontmatter and scripts. Plugin-eval reported deferred_cost_tokens-budget-high on benchmark-skill in both revisions. The [documented exception](../../../../plugins/adapt-skill/references/static-validation.md) excludes it from validation verdicts. Warnings covered trigger wording, estimated invocation cost, Python complexity and development tests omitted from staging. Estimated active cost rose from 519 to 535 tokens.

| Observed usage | ab21a4a8 | Revised R1 |
| --- | ---: | ---: |
| Input including cache | 136,863 | 136,874 |
| Cached input | 117,687 | 117,605 |
| Output | 3,366 | 3,616 |
