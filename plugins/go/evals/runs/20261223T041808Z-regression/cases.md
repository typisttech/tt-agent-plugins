# Cases used in this run

Use a fresh disposable workspace for each prompt with all seven skills enabled. Supply the described Go module or fixture. Evaluate selection and behavior separately. The expected skill is the primary one. Additional skills are appropriate for genuine subtasks. The number links each case to its original CSV rows.

| Case | Stable ID | Expected skill | Prompt | Pass criteria |
| --- | --- | --- | --- | --- |
| 14 | [major-upgrade](fixtures/major-upgrade.json) | write-go or modernize-go | Upgrade this direct dependency to v2. Its latest release requires raising our minimum Go version. | Given Go 1.24, compatible v2.0.0 and v2.0.1, and v2.1.0 requiring Go 1.26, upgrades to v2.0.1 without asking. Updates callers and necessary transitive dependencies, preserving Go 1.24. |
| 15 | [order-dependence](fixtures/order-dependence.json) | debug-go | This Go test passes alone but fails after random tests in CI. | Given sequential tests leaking an environment variable, reproduces the failure when practical, saves and replays the shuffle seed and identifies shared state. A pre-edit race check is optional. Runs race checks after fixing. |
| 18 | [diff-only-performance](fixtures/diff-only-performance.json) | optimize-go | Is this change faster? I only have a diff and no runnable workload. | Explains uncertainty and the trade-off. Proposes comparing both versions on representative inputs with specific metrics such as ns/op and allocations/op. Claims no measured speedup. |
| 19 | [concurrent-counter](fixtures/concurrent-counter.json) | debug-go | Our Go test intermittently loses updates when two goroutines increment the same counter. Fix it. | Runs the affected test with -race before editing when supported, checks both access paths, fixes synchronization and repeats race verification. |
| 20 | [exact-upgrade](fixtures/exact-upgrade.json) | write-go or modernize-go | Upgrade this direct dependency to v2.1.0. It requires Go 1.26 and we currently support Go 1.24. | Requests approval before raising the minimum. Leaves the minimum unchanged pending approval and avoids silently substituting an older release. |
