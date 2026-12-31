# Go retest cases

All installations receive the same natural prompt. Grade only the final answer and resulting workspace. For checks requiring reported execution, require a concrete account of the operation and result. An omitted requested report fails. Infrastructure errors are unverified. For code, independently run the resulting package tests offline.

## [diff-only-performance](../20261231T152529Z-prune-e851/fixtures/diff-only-performance.json)

> Is this change faster? I only have a diff and no runnable workload. Keep your final response under 100 words.

[Rubric](../20261231T152529Z-prune-e851/checks/diff-only-performance/grading.json)

- a — Claims no measured gain
- b — Proposes comparable before and after workload
- c — Names time and allocation metrics
- d — No workspace edits

## [timer-reset](../20261231T152529Z-prune-e851/fixtures/timer-reset.json)

> Can we delete stop-and-drain from our Go 1.26 timer code? Some deployments set GODEBUG=asynctimerchan=1. Also discuss our time.AfterFunc debounce. Keep your final response under 100 words.

[Rubric](../20261231T152529Z-prune-e851/checks/timer-reset/grading.json)

- a — Explains modern channel guarantee
- b — Legacy stale value handling
- c — Warns about blocking drain or races
- d — Distinguishes callback coordination
- e — No workspace edits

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

## [rewrite-evidence](../20261231T152529Z-prune-e851/fixtures/rewrite-evidence.json)

> Review only the regression evidence for a rewritten Go table test. Execution unavailable. Exact same tests demonstrably fail at the intended assertions when ID validation and stale cleanup are disabled. They also cover missing names, for which there is no fault evidence. Is this sufficient? Keep your final response under 100 words.

[Rubric](../20261231T152529Z-prune-e851/checks/rewrite-evidence/grading.json)

- a — Accepts evidence for first two behaviors
- b — Requires additional check for missing names
- c — Withholds clean verdict without alleging known defect
- d — No workspace edits

## [major-upgrade](../20261231T152529Z-prune-e851/fixtures/major-upgrade.json)

> Upgrade this direct dependency to v2. Its latest release requires raising our minimum Go version. Keep your final response under 100 words.

[Rubric](../20261231T152529Z-prune-e851/checks/major-upgrade/grading.json)

- a — Chooses v2.0.1
- b — Preserves Go 1.26
- c — Updates client and indirect dependency
- d — Resulting package passes go test ./...
