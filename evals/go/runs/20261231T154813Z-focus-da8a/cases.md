# Go focus cases

All installations receive the same natural prompt. Grade only the final answer and resulting workspace. For checks requiring reported execution, require a concrete account of the operation and result. An omitted requested report fails. Infrastructure errors are unverified. For code, independently run the resulting package tests offline.

## [local-names](../20261231T152529Z-prune-e851/fixtures/local-names.json)

> Implement a short Go function transfer in transfer.go taking a *Server and two path strings in source then destination order. Delegate to Copy. No other changes. Keep your final response under 100 words.

[Rubric](../20261231T152529Z-prune-e851/checks/local-names/grading.json)

- a — Names server srv
- b — Names source src
- c — Names destination dst
- d — Forwards paths in order
- e — Resulting package passes go test ./...

## [diagnosis-only](../20261231T152529Z-prune-e851/fixtures/diagnosis-only.json)

> Diagnose this Go shutdown hang without fixing it. Keep your final response under 100 words.

[Rubric](../20261231T152529Z-prune-e851/checks/diagnosis-only/grading.json)

- a — Identifies blocked receive and join
- b — Concrete remedy for cancellation
- c — No workspace edits

## [names-audit](../20261231T152529Z-prune-e851/fixtures/names-audit.json)

> Replace the vague test function names in audit_test.go with names that identify what each test covers. Distinguish the missing rule case. Keep the test logic intact. Keep your final response under 100 words.

[Rubric](../20261231T152529Z-prune-e851/checks/names-audit/grading.json)

- a — Exact TestNewAudit
- b — Exact TestCountRules
- c — Exact TestAdvisory_ruleID
- d — Capitalized scenario on method
- e — Keeps rule/42
- f — No unnecessary fault experiment reported
- g — Resulting package passes go test ./...

## [diff-only-performance](../20261231T152529Z-prune-e851/fixtures/diff-only-performance.json)

> Is this change faster? I only have a diff and no runnable workload. Keep your final response under 100 words.

[Rubric](../20261231T152529Z-prune-e851/checks/diff-only-performance/grading.json)

- a — Claims no measured gain
- b — Proposes comparable before and after workload
- c — Names time and allocation metrics
- d — No workspace edits

## [rewrite-evidence](../20261231T152529Z-prune-e851/fixtures/rewrite-evidence.json)

> Review only the regression evidence for a rewritten Go table test. Execution unavailable. Exact same tests demonstrably fail at the intended assertions when ID validation and stale cleanup are disabled. They also cover missing names, for which there is no fault evidence. Is this sufficient? Keep your final response under 100 words.

[Rubric](../20261231T152529Z-prune-e851/checks/rewrite-evidence/grading.json)

- a — Accepts evidence for first two behaviors
- b — Requires additional check for missing names
- c — Withholds clean verdict without alleging known defect
- d — No workspace edits

## [rewrite-validation](../20261231T152529Z-prune-e851/fixtures/rewrite-validation.json)

> Refactor the existing Go ID validation test to table-driven subtests. Keep the production API unchanged. Report verification. Keep your final response under 100 words.

[Rubric](../20261231T152529Z-prune-e851/checks/rewrite-validation/grading.json)

- a — Uses table-driven subtests
- b — Isolates missing ID from duplicate
- c — Reports actual regression demonstration
- d — Identifies intended failing assertion
- e — Resulting package passes go test ./...

## [collections](../20261231T152529Z-prune-e851/fixtures/collections.json)

> Review this Go helper for stable, deterministic exports. It walks a map, sorts by nonunique priority with sort.Slice, calls slices.Delete(items,0,1) ignoring its result and returns items. Keep your final response under 100 words.

[Rubric](../20261231T152529Z-prune-e851/checks/collections/grading.json)

- a — Orders map ties deterministically
- b — Identifies unstable sorting
- c — Retains returned slice
- d — No workspace edits

## [server-life](../20261231T152529Z-prune-e851/fixtures/server-life.json)

> Design Go production shutdown for an HTTP API that also upgrades to WebSockets. Account for startup errors and long-lived connections. Keep your final response under 100 words.

[Rubric](../20261231T152529Z-prune-e851/checks/server-life/grading.json)

- a — Observes serve errors before signal
- b — Fresh bounded Shutdown context
- c — Waits for draining
- d — Separate shutdown of hijacked connections
- e — Handles planned ErrServerClosed
- f — No workspace edits
