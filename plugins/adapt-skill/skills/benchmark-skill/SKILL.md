---
name: benchmark-skill
description: Design, run or repeat benchmarks for skills and plugins. Measure baseline behavior, skill selection, skill impact or changes between revisions.
---

Keep evaluated skills unchanged. Write only cases, grading material, reports and supporting evidence. Report findings and limitations without recommending or applying cuts.

## Choose tests

Honor the requested scope. For an unspecified benchmark, offer any combination of the following and wait for a choice. Reuse the caller's scope and configurations.

| Test | Measurement |
| --- | --- |
| Baseline test | Check behavior with only verified runtime built-in skills. For pruning, return verdicts by instruction and criterion. |
| Skill selection test | Use natural prompts without named skills or injected guidance. Check intended activation and near misses independently of task success. |
| Skill impact test | Compare matched tasks with the baseline and each requested skill variant. |
| Change impact test | Compare two revisions on changed cases or the full suite. Report improvements, regressions and unchanged outcomes. |

Include a skill selection test by default for upstream comparisons unless the user narrows the scope. Keep direct revision comparisons independent of skill selection.

## Plan and run

Use the [benchmark procedure](references/benchmark.md) for planning, isolation, grading and archiving. Follow [case design](references/case-design.md) and use the [runner](references/runner.md). Confirm the ordered model and effort pairs separately for each live run, including reruns. Never infer permission from an adaptation target or editing approval.

Run [static validation](../../references/static-validation.md) once per distinct frozen non-baseline variant before preflight. If any check fails or required validation is incomplete, stop the entire run before inference, including baseline jobs. Follow the shared stop-and-ask procedure and wait for the user’s decision.

Check required dependencies for every job. Warn by name about missing or incompatible tools and describe the affected capability. Use a verified equivalent where possible. If isolation or readiness cannot be established, block the run and return the gaps to the caller.
