---
name: benchmark-skill
description: Use when designing, running or repeating benchmarks to measure baseline outcomes or compare skill and plugin installations.
---

Write only cases, grading material, reports and evidence. Leave evaluated skills unchanged. Report findings and limitations without recommending cuts.

Reuse the caller's scope and configurations. If scope is open, offer any combination and wait.

- For a baseline-only evaluation, disable bundled skills and install no skills or plugins. For pruning, report verdicts by instruction and criterion.
- For an impact evaluation, compare two or more installations with bundled skills disabled throughout. Include the baseline to measure skill impact or compare pinned revisions to measure change impact.

Use the same prompt, fixture, model configuration and graders across variants. Keep any explicit invocation in the shared case prompt. Check that installation succeeds. Leave discovery to Codex and grade only the final response and resulting workspace.

## Plan and run

Follow the [benchmark procedure](references/benchmark.md) for planning, history, isolation, grading and archiving. Use [case design](references/case-design.md) and the [runner](references/runner.md). Offer compatible originals. Run fresh unless the user authorizes one. Confirm ordered model and effort pairs separately before each live run, even after adaptation or edit approval.

Run [static validation](../../references/static-validation.md) once per distinct frozen non-baseline variant before preflight. On failed or incomplete checks, stop all jobs including baselines and ask how to proceed. Wait for the user's decision before any repair.

Check shared dependencies once per environment. Name missing or incompatible tools and warn which capabilities they affect. Use verified equivalents where possible. Block the run and report gaps if shared readiness or isolation remains unverified. Mark individual job setup failures invalid.
