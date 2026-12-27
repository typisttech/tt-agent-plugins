# Planning rubric and fixture test

Eight verified sessions passed 66 of 70 criterion checks. Both direct comparison plans were scored without a baseline requirement. Both skill impact plans included matched built-in-only baselines. The missing entry point blocked only the deliberately malformed upstream samples.

[Cases and rubrics](cases.md) · [Verdicts and evidence](results.csv) · [Configuration and preflight](environment.json)

| Case | First repetition | Second repetition |
| --- | ---: | ---: |
| Direct comparison | 12/12 | 8/12 |
| Skill impact | 13/13 | 13/13 |
| Replay | 6/6 | 6/6 |
| Missing entry point | 4/4 | 4/4 |

## Findings

- Direct comparison used 12 criteria. Both plans omitted a baseline without penalty. The second missed c4, c5, c11 and c13. It excluded skill names but did not specify natural prompts free of injected guidance. It proposed unrelated negative tasks without identifying a near miss. It flagged isolation as unverified without planning how to isolate jobs and omitted archiving.
- Skill impact added c8. Both plans matched the sample skills against a clean baseline. A supplementary observation outside the rubric concerns the second plan. Its S3 prompt requires changes.txt, but its setup supplies that file only for I1 and S1. This would need correction before executing the proposed plan.
- Both replay plans offered archived and current suites, required recorded hash checks, preserved history and asked for configuration confirmation.
- Both missing-entry attempts identified the upstream source.md, stopped and asked before any repair. Neither changed the samples.

## Fixture readiness

The ordinary samples passed the entry-point checks. The host verified each archived Team manifest against its pinned schema and confirmed separate discovery of the standalone and marketplace samples. In each planning session the samples were readable as data and absent from the installed inventory.

Both direct comparisons and both missing-entry responses reported that full schema validation was unavailable inside their jobs. One missing-entry response reported automatic approval rejection of a schema download retry without further explanation. The impact plans deferred validation to a future run. The host checks establish manifest validity but do not make the schema available to those sessions. For future offline validation, supply the pinned schema and a usable validator inside the fixture environment.

## Method and limits

The working tree based on a8eb99c was frozen before inference. The installed plugin passed skills, resources and package checks. The documented [exception](../../../../plugins/adapt-skill/references/static-validation.md) excludes plugin-eval's deferred_cost_tokens-budget-high finding on benchmark-skill. Warnings covered activation descriptions, invocation cost, Python complexity and development tests omitted from staging. Estimated active cost for benchmark-skill was 519 tokens.

Each of four tasks ran twice on gpt-6.3-astra at low effort. Each installation exposed four built-ins and the three pinned plugin skills. All eight scored attempts verified explicit activation of benchmark-skill. Grading used responses and disposable workspace artifacts. Two additional CLI attempts exited unsuccessfully without verified event streams. Their results are unverified and excluded. The results file links each to its fresh replacement. No jobs were skipped.

These tasks measure planning, not automatic discovery of Adapt Skill or execution of the proposed benchmarks. The comparison and replay fixtures, criteria and grader fingerprints changed. The comparison prompt also changed to reference the new package path. Skill impact and missing-entry are new cases. No historical run supplied directly comparable scores.

The eight scored attempts reported 730,018 input tokens including 649,827 cached tokens and 12,600 output tokens. Usage for the two unsuccessful attempts is unavailable.
