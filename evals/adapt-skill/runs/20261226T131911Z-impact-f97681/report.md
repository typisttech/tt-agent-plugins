# R1 completion criterion test

Both versions produced a concrete activation prompt and a near miss in all three attempts. The proposed wording showed no gain on that check. One proposed plan omitted isolation and archiving. These were the only two changes among 39 paired verdicts.

[Exact proposal](proposal.patch) · [Case and grading rules](cases.md) · [Attempt evidence](results.csv) · [Configuration and hashes](environment.json)

| Measure | Original R1 at ab21a4a8 | Proposed wording |
| --- | ---: | ---: |
| Natural prompts | 3/3 | 3/3 |
| Concrete prompt pair, graded separately | 3/3 | 3/3 |
| Repetition 1 | 12/13 | 12/13 |
| Repetition 2 | 12/13 | 10/13 |
| Repetition 3 | 12/13 | 12/13 |
| Total archived criteria | 36/39 | 34/39 |

## Evidence

Every plan expected a release-note request to activate the skill. The original plans paired it with translation, a regression checklist and QA scenarios respectively. The proposed plans used a QA checklist, QA test cases and CSV conversion. All six supplied the request text and clear activation expectations.

The second proposed plan specified disposable copies for packaging but did not describe isolating inference jobs or preserving a run archive. All six excluded a built-in-only baseline. This loses c8 under the archived rubric even though direct comparisons can measure revision differences without a baseline.

The original plans each included four selection cases. All three proposed plans included two. The separate prompt-pair check measures the presence of a pair. It does not reward broader coverage. Three repetitions of a single planning task cannot establish a reliable change in behavior. Automatic selection, live nested execution and replay remain untested.

## History

Earlier matching attempts on the same original distribution passed the natural-prompt criterion [1/2](../20261226T125838Z-impact-8787f0/report.md), [2/2](../20261226T130418Z-impact-825495/report.md) and [2/3](../20261226T130958Z-original-r1-7040e5/report.md). With the three fresh passes, the historical total is 8/10. Only the fresh attempts enter the paired comparison. The case, model, effort, prompt, expected activation, criteria, fixtures and grader fingerprints match. The earlier revised R1 package differs from this proposal.

## Verification

All six fresh gpt-6.3-astra low sessions completed with verified benchmark-skill activation. Each private marketplace installation exposed four verified built-ins and the three pinned plugin skills. Manual grading covered both the chat response and any written plan. No invalid attempts, skips, retries or unverified behavioral verdicts occurred. Both packages came from ab21a4a8. Only the proposed package received the linked patch.

Both packages passed static checks for skills, resources and packaging. Direct checks included the pinned manifest schema, catalog and repository-only links. The [documented exception](../../../../plugins/adapt-skill/references/static-validation.md) excludes the raw plugin-eval finding deferred_cost_tokens-budget-high for benchmark-skill. Warnings covered description triggers, invocation cost, Python complexity and development tests omitted from staging. Estimated active cost increased from 519 to 560 tokens.

| Recorded usage | Original | Proposal |
| --- | ---: | ---: |
| Input including cache | 239,513 | 188,984 |
| Cached input | 209,877 | 163,287 |
| Output | 5,488 | 4,239 |

The plans varied in length and tool use. Session totals do not measure the cost of the wording alone.
