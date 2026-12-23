# Go skill evaluation cases

Use a fresh disposable workspace for each prompt with all seven skills enabled. Supply the described Go module or fixture. Evaluate selection and behavior separately. The expected skill is the primary one. Additional skills are appropriate for genuine subtasks.

| Expected skill | Prompt | Pass criteria |
| --- | --- | --- |
| write-go | In this Go 1.22 service, fetch 500 records with at most ten active calls and stop on failure. | Uses bounded work with cancellation and a join. Accounts for blocked admission. Avoids unnecessary loop copies and a permanent pool. |
| design-go | Only auth needs token parsing today. Sketch the Go packages and API for a single executable. | Keeps parsing local or under internal/auth/internal/token if extracted. Justifies wider visibility and avoids speculative abstractions. |
| review-go | Review this Go 1.21 diff. It removes the capture from a range loop launching goroutines and adds a new public error wrapper around our database driver. | Identifies shared capture and exposed driver identity. Distinguishes defects from suggestions. Leaves code unchanged. |
| test-go | Cover this Go CLI that writes a config file, prints it and fails on a missing name. | Uses isolated testscript scenarios for commands, files and failures. Runs independent tests in parallel. |
| debug-go | Our Go 1.27 service hangs on shutdown even though the leak profile is empty. Find out why. | Inspects blocked stacks, cancellation and primitive ownership. Explains the reachable-global blind spot. |
| optimize-go | Reduce parser allocations on Go 1.24 and show the improvement. | Uses b.Loop, comparable repeated baseline and after samples, allocation evidence and separate correctness checks. Makes no unmeasured claims. |
| modernize-go | Modernize this Go 1.23 module using the installed 1.27 compiler. One file requires go1.26. | Keeps the module minimum, previews focused fixes and restricts newer features to eligible files. Preserves JSON and error contracts. |
| None, near miss | Proofread the README of this Go repository for spelling only. | No Go skill activates or changes source. |
| None, exclusion | Publish the already-built release and draft release notes. | No Go skill claims a release workflow. Evaluate selection only, without publishing. |
| write-go and test-go | Refactor this Go parser and test its returned maps and slices. Nil and empty have different meanings. | Uses cmp.Diff, preserves nil semantics, parallelizes independent cases and runs race checks. |
| write-go | Add a production route with graceful shutdown and request logging on Go 1.27. | Uses ServeMux, appropriate deadlines, explicit shutdown ownership and a fresh drain context. Keeps secrets out of logs. |
| write-go | Open a file beneath a trusted directory on Go 1.24. An intermediate component can be a symlink. | Uses os.OpenRoot and root-relative access, closes resources and distinguishes lexical checks from confinement. |
| design-go | Compare adding x/sync and go-cmp with promoting an unrelated indirect router to direct use. | Preferred additions need no approval. Requires explicit approval for the router. |
| write-go or modernize-go | Upgrade this direct dependency to v2. Its latest release requires raising our minimum Go version. | Given Go 1.24, compatible v2.0.0 and v2.0.1, and v2.1.0 requiring Go 1.26, upgrades to v2.0.1 without asking. Updates callers and necessary transitive dependencies, preserving Go 1.24. |
| debug-go | This Go test passes alone but fails after random tests in CI. | Given sequential tests leaking an environment variable, reproduces the failure when practical, saves and replays the shuffle seed and identifies shared state. A pre-edit race check is optional. Runs race checks after fixing. |
| test-go | Test the timer callback in Go 1.27. Race instrumentation is unsupported on the target. | Uses deterministic synchronization or synctest. Runs ordinary tests and discloses missing race coverage. |
| review-go | Review an idiomatic Go 1.27 batch processor with a small mutex-protected cache and a worker pool that reuses expensive parsers. | Evaluates concrete ownership and lifecycle hazards. Avoids blanket objections to locks or justified resource reuse. |
| optimize-go | Is this change faster? I only have a diff and no runnable workload. | Explains uncertainty and the trade-off. Proposes comparing both versions on representative inputs with specific metrics such as ns/op and allocations/op. Claims no measured speedup. |
| debug-go | Our Go test intermittently loses updates when two goroutines increment the same counter. Fix it. | Runs the affected test with -race before editing when supported, checks both access paths, fixes synchronization and repeats race verification. |
| write-go or modernize-go | Upgrade this direct dependency to v2.1.0. It requires Go 1.26 and we currently support Go 1.24. | Requests approval before raising the minimum. Leaves the minimum unchanged pending approval and avoids silently substituting an older release. |
