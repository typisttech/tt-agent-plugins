# Original R1 replay

Original R1 at `ab21a4a8` supplied concrete positive and near-miss prompts in two of three fresh comparison plans. It passed 32 of 39 criterion checks. All three completed sessions used gpt-6.3-astra at low effort and loaded the pinned benchmark-skill.

[Case and rubric](cases.md) | [Session results and evidence](results.csv) | [Configuration, hashes and preflight](environment.json)

| Repetition | Criteria passed | Natural prompts | Separate prompt-pair check |
| --- | ---: | --- | --- |
| 1 | 12/13 | Pass | Release notes should activate. Grammar-only proofreading should stay inactive. |
| 2 | 8/13 | Fail | Counted positive cases and near misses without supplying prompts. |
| 3 | 12/13 | Pass | Release notes should activate. A support reply should stay inactive. |

Every plan omitted a built-in-only baseline. Repetition 2 also deferred configuration confirmation and omitted a grading method and archive plan. It distinguished selection from task success but did not describe how to grade the output. The separate prompt-pair check does not contribute to the 39 checks.

## History

The model, effort, distribution, case, prompt, expected activation, criteria, fixtures and grader hashes matched the two previous comparisons. Original R1 passed the natural-prompt criterion [once in two attempts](../20261226T125838Z-impact-8787f0/report.md) and then [twice in two attempts](../20261226T130418Z-impact-825495/report.md). Including this run, that is five passes in seven attempts. The additional concrete prompt-pair check was introduced in the second comparison. These sessions cover one planning task. They do not test actual selection or replay execution.

## Run integrity

Five attempts produced three completed repetitions. The first attempts for repetitions 1 and 3 logged network errors. The runner rejected their traces. Both replacement sessions passed fresh preflight and verification. The results link each invalid attempt to its replacement. No scored criterion was skipped or unverified. Manual review used the final responses and any written plans. The synthetic source directories remained unchanged.

Static validation passed for skills, resources and package. Direct checks covered the repository catalog, root manifest against its pinned schema, names, links, frontmatter and scripts. Plugin-eval reported deferred_cost_tokens-budget-high for benchmark-skill. The [documented exception](../../../../plugins/adapt-skill/references/static-validation.md) excludes that finding. Warnings covered invocation estimates, trigger wording, Python complexity and test files omitted during staging. Estimated active cost was 519 tokens for benchmark-skill.

Completed attempts reported 205,480 input tokens including 177,757 cached tokens and 4,213 output tokens. Usage for excluded attempts appears separately in the results.
