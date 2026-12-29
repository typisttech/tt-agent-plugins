---
name: verify
description: Use when checking changes on request, after implementation or merge resolution, during review, and before committing, pushing or reporting completion.
---

# Verify

Group edits by milestone. Report evidence only. Leave fixes, review initiation,
commits and pushes to the caller.

## Scope

Identify the revision, staged, unstaged and relevant untracked inputs, affected
components and shared dependencies. For reviews, compare against the intended base.

- **Quick** runs representative affected checks during iteration.
- **Full** is the default on request and before completion. Cover applicable
  builds, formatting, lint, types, tests and repository-specific checks.
- **CI parity** reproduces applicable jobs locally, including setup, versions,
  matrix, flags and services. Explain hosted differences. For explicit CI-only
  requests inspect hosted results for the exact target without running locally.

## Plan and run

For a substantial batch, delegate discovery and execution together to one fresh
Luna Low worker first when permitted. Supply scope, mode, workspace, prior evidence
and these instructions. Workers run directly without further delegation. Handle
trivial or nondelegable checks directly. The caller judges coverage.

1. Follow user and repository instructions. Inspect aggregate commands and their
   underlying scripts, then CI jobs and reusable workflows. Fill gaps with available
   domain skills and toolchain conventions. Deduplicate overlapping checks.
2. Reuse earlier results only for equivalent inputs, dependencies, environment,
   commands and configuration. Rerun affected or uncertain checks.
3. Use project-local tooling and locked dependencies. Preserve user files and
   index. Isolate write-producing checks. Run independent checks concurrently
   when safe and continue them after failures.
4. To attribute failures, repeat the failing check on an isolated base with
   equivalent setup. Replay flaky tests selectively with the original seed.
   Preserve initial failures, seeds and retry outcomes even after a pass.

## Report

Give mode, target, counts and concise commands with relevant diagnostics.

- **PASS** succeeded.
- **FAIL** failed. Identify confirmed baseline or intermittent failures.
- **BLOCKED** lacks a prerequisite. Name it.
- **SKIP** is outside scope or depends on a failed check. Explain why.
- **REUSED** cites the original outcome and why it applies.

Account for each check. Flag material gaps, missing automation and CI jobs
that silently skip or tolerate failures. Label partial verification explicitly.
