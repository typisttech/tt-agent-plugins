---
name: benchmark-skill
description: Use when designing, running or repeating benchmarks to measure baseline outcomes or compare skill and plugin installations.
---

Write only evaluation plans, cases, grading material, reports and evidence. Leave evaluated skills unchanged. Report findings and limitations without recommending cuts.

Reuse the caller's scope and configurations. If scope is open, offer any combination and wait.

- For a baseline-only evaluation, disable bundled skills and install no skills or plugins. For pruning, report verdicts by instruction and criterion.
- For an impact evaluation, compare two or more installations with bundled skills disabled throughout. Include the baseline to measure skill impact or compare pinned revisions to measure change impact.

Use the same prompt, fixture, model configuration and graders across variants. Include an explicit invocation only when the task calls for it. Check that installation succeeds. Leave discovery to Codex. Immediately grade only the final answer and resulting workspace of each fresh attempt, even if Codex misses an installed skill.

## Plan and run

Before using archived inputs for a rerun, recompute the runner's case, fixture and grader hashes and match them against `environment.json`. Do not use inputs with missing or mismatched hashes. If the user requests a historical comparison, compare scores directly only when task inputs, grading and runtime conditions match.

Follow the [benchmark procedure](references/benchmark.md) through archiving and failure investigation. Predeclare regression gates for impact evaluations. Reserve unseen holdouts before refinement. State in the plan how frozen graders will assess each fresh final answer and resulting workspace against the criteria.

For every live run and rerun, ask the user to confirm each model ID and reasoning effort in execution order. Wait for that confirmation separately from launch approval, even for unchanged settings. For investigations, both may be explicit in advance per run.

Run [static validation](../../references/static-validation.md) once per distinct frozen non-baseline variant before preflight. On failed or incomplete checks, stop all jobs including baselines and ask how to proceed. Wait for the user's decision before any repair.

Check shared dependencies once per environment. Name missing or incompatible tools and warn which capabilities they affect. Use verified equivalents where possible. Block the run and report gaps if shared readiness or isolation remains unverified. Mark individual job setup failures invalid.
