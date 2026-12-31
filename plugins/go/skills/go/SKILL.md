---
name: go
description: Use when designing, writing, refactoring, explaining, reviewing, testing, debugging, profiling, optimizing or modernizing Go (Golang) code, APIs and dependencies. Skip prose-only work, general spec reviews and releases.
---

Read [project rules](references/project.md) first. Combine workflows as needed. Leave files unchanged for explanation, design, review, diagnosis or assessment alone.

Reproduce bugs before editing when practical. Trace callers to the shared cause. Add regression tests and rerun the reproducer.

Consult relevant guides first.

| Guide | Check |
| --- | --- |
| [Design](references/design.md) | Variable names, imports, exports, constructors, interfaces, generics |
| [Errors](references/errors.md) | Identity, cleanup, logging boundaries |
| [Concurrency](references/concurrency.md) | Ownership, cancellation, bounded work, synchronization, timers |
| [HTTP](references/http.md) and [logging](references/logging.md) | Service lifetimes, leaks, secrets |
| [Standard library](references/stdlib.md) | Versions, replacement semantics, allocations, wire formats |
| [Testing](references/testing.md) | Test rewrites (authors and reviewers), coverage, error checks, flaky tests, top-level names |
| [Dependencies](references/dependencies.md) | Module selection, additions, promotions and upgrades |

## Design

Show minimal packages, signatures, construction and usage at a call site. Justify exports, abstractions and dependencies. Explain import direction, compatibility and ownership of state, locks, cleanup and tests. Consider two instances, failed initialization and external callers.

## Write

Reuse existing code, libraries and platform features. Minimize changes while preserving validation, cleanup, error handling and synchronization. Test changed branches and parsers. Limit [`go fix`](references/modernize.md) to touched code.

## Review

Trace callers and tests. Check per-file Go versions and build tags. Lead with reproducible defects, location, trigger, impact and remedy. Separate compatibility and maintenance risks from optional idioms. Honor requested format and severity. State verification gaps and whether actionable findings remain.

## Test

Test success, limits and failures at the smallest real boundary. Follow test naming, comparison and parallelism rules. Start with focused cases. Run fuzz seeds and bounded fuzzing when feasible. Save reproducers. Report coverage and gaps.

## Debug

Use [diagnostics](references/debugging.md). Capture failure, build context and minimal reproducer. Verify compiled files and execution paths before blaming caches. Trace waits to owners. Save shuffle seeds and isolate shared state. If races are plausible, run `-race` before edits. Reproduce version issues with the minimum toolchain and tags. Test hypotheses individually. Report evidence, cause, reproducer and minimal fix.

## Optimize

Define metrics and invariants. [Measure](references/performance.md) a representative baseline. Profile, change one proven bottleneck and remeasure. Verify correctness separately. Report commands, conditions, results, variance, uncertainty and trade-offs. Without data, propose a workload and metrics for comparison. Claim only measured gains.

## Modernize

Identify modules, packages and build tags. [Preview `go fix`](references/modernize.md) before applying or reviewing fixes. Apply only authorized fixes. Check library, concurrency, test and error contracts. Explain deferrals.

## Verify

After edits run project checks. Report changes, failures, skips and limits.
