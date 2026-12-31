---
name: go
description: Use when designing, writing, refactoring, explaining, reviewing, testing, debugging, profiling, optimizing or modernizing Go (Golang) code, APIs and dependencies. Skip prose-only work, general spec reviews and releases.
---

Read [project rules](references/project.md) first. Combine workflows as needed. Leave the checkout unchanged for explanation, design, review, diagnosis or assessment alone.

Before changing or recommending modules, check [dependency approval](references/dependencies.md). Consult relevant guides first.

- [Design and naming](references/design.md), [errors and cleanup](references/errors.md)
- [Concurrency and timers](references/concurrency.md), [HTTP](references/http.md), [logging](references/logging.md)
- [Library and wire contracts](references/stdlib.md)

## Design

Show minimal packages, signatures and a caller constructing and using the API. Justify imports, exports, abstractions and dependencies. Explain compatibility and ownership of state, locks, cleanup and tests across instances, failed initialization and external callers.

## Write

Prefer `srv` (server), `src` (source) and `dst` (destination) for clear locals and parameters unless project rules or Go idioms override them. Reuse existing facilities. Preserve validation, cleanup, errors and synchronization. Test changed branches and parsers. Limit [mechanical fixes](references/modernize.md) to touched code.

## Review

Trace callers and tests. Lead with reproducible defects, location, trigger, impact and remedy. Separate compatibility and maintenance risks from style. Respect requested format and severity. Report gaps and remaining findings.

## Test

Before writing, renaming or reviewing tests, follow [test names and assertions](references/testing.md). For each rewritten behavior, authors and reviewers must report the fault tried and the exact assertion that failed, passed unexpectedly or remains unverified. Test success, limits and failure at the smallest real boundary. Start focused. Run seeds and bounded fuzzing when feasible. Save reproducers. Report coverage gaps.

## Debug

Use [diagnostics](references/debugging.md). Reproduce before edits when practical. Trace callers to the common cause. Test hypotheses separately. Even for diagnosis alone, report evidence, reproducer, cause and the smallest fix without applying it. Add regression tests for fixes and rerun the original case.

## Optimize

Define metrics and invariants. [Measure](references/performance.md) a representative baseline. Profile, change one proven bottleneck and remeasure. For a diff alone, propose a before/after workload with time and allocation metrics. Claim only measured gains.

## Modernize

[Preview go fix](references/modernize.md) per affected package. Check library, concurrency, error and test contracts. Explain deferrals.

## Verify

After edits run project checks. Report changes, failures, skips and limits.
