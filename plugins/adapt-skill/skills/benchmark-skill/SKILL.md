---
name: benchmark-skill
description: Design, run or repeat skill and plugin benchmarks for baseline behavior, skill selection, skill impact or revision changes.
---

Write only cases, grading material, reports and evidence. Leave evaluated skills unchanged. Report findings and limitations without recommending cuts.

Reuse the caller's scope and configurations. If scope is open, offer any combination and wait.

| Test | Measurement |
| --- | --- |
| Baseline test | Check behavior with only verified runtime built-ins. For pruning, report verdicts by instruction and criterion. |
| Skill selection test | Plan and run selection tests with natural prompts that omit skill names and injected guidance. Score activation and near misses separately from task success. |
| Skill impact test | Compare matched tasks across the baseline and each requested variant. |
| Change impact test | Compare two revisions on changed cases or the full suite. Report improvements, regressions and unchanged outcomes. |

Include skill selection by default for upstream comparisons. Keep it independent of direct revision comparisons.

## Plan and run

Follow the [benchmark procedure](references/benchmark.md) for planning, isolation, grading and archiving. Use [case design](references/case-design.md) and the [runner](references/runner.md). Confirm ordered model and effort pairs separately before each run or rerun, even after adaptation or edit approval.

Run [static validation](../../references/static-validation.md) once per distinct frozen non-baseline variant before preflight. On failed or incomplete checks, stop all jobs including baselines and ask how to proceed. Wait for the user's decision before any repair.

Check each job's dependencies. Name missing or incompatible tools and warn which capabilities they affect. Use verified equivalents where possible. Block the run and report gaps if readiness or isolation remains unverified.
