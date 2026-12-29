---
name: verify
description: Use when checking changes on request, after implementation or merge resolution, during review, and before committing, pushing or reporting completion.
---

# Verify

Batch edits by milestone. Leave fixes, reviews, commits and pushes to the caller.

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

When permitted, delegate substantial batches to one fresh worker under the active model policy.
Supply scope, mode, workspace, evidence and these steps. Workers never
redelegate. Run trivial or nondelegable checks directly. Judge coverage yourself.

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

Give mode, target, counts, commands and diagnostics. Label each check.

- **PASS** or **FAIL** marks completed checks. Flag baseline or intermittent failures.
- **BLOCKED** lacks a prerequisite. Name it.
- **SKIP** is outside scope or depends on a failed check. Explain why.
- **REUSED** cites the original outcome and why it applies.

Report partial coverage, missing automation and CI jobs that skip checks
or tolerate failures.
