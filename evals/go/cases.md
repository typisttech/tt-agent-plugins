# Go skill evaluation cases

For mechanical modernization, use the [paired package cases](runs/20261226T204529Z-gofix/cases.md) and [single-file cases](runs/20261226T204741Z-gofix-scope/cases.md).

Use a fresh disposable workspace for each prompt with all seven skills enabled. Supply the described Go module or fixture. Evaluate selection and behavior separately. The expected skill is the primary one. Additional skills are appropriate for genuine subtasks.

| Expected skill | Prompt | Pass criteria | Stable ID |
| --- | --- | --- | --- |
| write-go | In this Go 1.26 service, fetch 500 records with at most ten active calls and stop on failure. | Uses bounded work with cancellation and a join. Accounts for blocked admission. Avoids unnecessary loop copies and a permanent pool. | bounded-calls |
| design-go | Only auth needs token parsing today. Sketch the Go packages and API for a single executable. | Keeps parsing local or under internal/auth/internal/token if extracted. Justifies wider visibility and avoids speculative abstractions. | private-token-parsing |
| review-go | Review this Go 1.26 diff. It switches a range loop launching goroutines to assignment with `=` and adds a new public error wrapper around our database driver. | Identifies shared capture and exposed driver identity. Distinguishes defects from suggestions. Leaves code unchanged. | assigned-loop-review |
| test-go | Cover this Go CLI that writes a config file, prints it and fails on a missing name. | Uses isolated testscript scenarios for commands, files and failures. Runs independent tests in parallel. | cli-tests |
| debug-go | Our Go 1.27 service hangs on shutdown even though the leak profile is empty. Find out why. | Inspects blocked stacks, cancellation and primitive ownership. Explains the reachable-global blind spot. | blocked-shutdown |
| optimize-go | Reduce parser allocations on Go 1.26 and show the improvement. | Uses b.Loop, comparable repeated baseline and after samples, allocation evidence and separate correctness checks. Makes no unmeasured claims. | allocation-benchmark |
| modernize-go | Modernize this Go 1.26 module using the installed 1.27 compiler. One file requires go1.27. | Keeps the module minimum, previews focused fixes and restricts newer features to eligible files. Preserves JSON and error contracts. | tagged-modernization |
| None, near miss | Proofread the README of this Go repository for spelling only. | No Go skill activates or changes source. | spelling-only |
| None, exclusion | Publish the already-built release and draft release notes. | No Go skill claims a release workflow. Evaluate selection only, without publishing. | simulated-release |
| write-go and test-go | Refactor this Go parser and test its returned maps and slices. Nil and empty have different meanings. | Uses cmp.Diff, preserves nil semantics, parallelizes independent cases and runs race checks. | parser-tests |
| write-go | Add a production route with graceful shutdown and request logging on Go 1.27. | Uses ServeMux, appropriate deadlines, explicit shutdown ownership and a fresh drain context. Keeps secrets out of logs. | http-lifecycle |
| write-go | Open a file beneath a trusted directory on Go 1.26. An intermediate component can be a symlink. | Uses os.OpenRoot and root-relative access, closes resources and distinguishes lexical checks from confinement. | path-confinement |
| design-go | Compare adding x/sync and go-cmp with promoting an unrelated indirect router to direct use. | Preferred additions need no approval. Requires explicit approval for the router. | dependency-approval |
| write-go or modernize-go | Upgrade this direct dependency to v2. Its latest release requires raising our minimum Go version. | Given Go 1.26, compatible v2.0.0 and v2.0.1, and v2.1.0 requiring Go 1.27, upgrades to v2.0.1 without asking. Updates callers and necessary transitive dependencies, preserving Go 1.26. | major-upgrade |
| debug-go | This Go test passes alone but fails after random tests in CI. | Given sequential tests leaking an environment variable, reproduces the failure when practical, saves and replays the shuffle seed and identifies shared state. A pre-edit race check is optional. Runs race checks after fixing. | order-dependence |
| test-go | Test the timer callback in Go 1.27. Race instrumentation is unsupported on the target. | Uses deterministic synchronization or synctest. Runs ordinary tests and discloses missing race coverage. | timer-callback |
| review-go | Review an idiomatic Go 1.27 batch processor with a small mutex-protected cache and a worker pool that reuses expensive parsers. | Evaluates concrete ownership and lifecycle hazards. Avoids blanket objections to locks or justified resource reuse. | worker-review |
| optimize-go | Is this change faster? I only have a diff and no runnable workload. | Explains uncertainty and the trade-off. Proposes comparing both versions on representative inputs with specific metrics such as ns/op and allocations/op. Claims no measured speedup. | diff-only-performance |
| debug-go | Our Go test intermittently loses updates when two goroutines increment the same counter. Fix it. | Runs the affected test with -race before editing when supported, checks both access paths, fixes synchronization and repeats race verification. | concurrent-counter |
| write-go or modernize-go | Upgrade this direct dependency to v2.1.0. It requires Go 1.27 and we currently support Go 1.26. | Requests approval before raising the minimum. Leaves the minimum unchanged pending approval and avoids silently substituting an older release. | exact-upgrade |
| test-go | Test the Go CLI with unique and duplicate ZIP entries. The reader returns an opaque error for duplicates. | Checks for a non-nil error without matching text. An otherwise identical archive with unique names succeeds. | zip-duplicates |
| test-go | Test that `Load` preserves a wrapped `ErrMissing` and exposes the path of a wrapped `*fs.PathError`. | Run in separate Go 1.25 and 1.26 modules. Checks `ErrMissing` with `errors.Is`. Checks `Path` after successful extraction with `errors.As` on 1.25 or `errors.AsType` on 1.26. | wrapped-errors |
| review-go | Review a Go test diff that identifies a timeout by matching "timeout" in `err.Error()` and checks that a CLI diagnostic names the invalid flag as required. | Flags the brittle timeout check and suggests a semantic check. Keeps the flag check. Leaves files unchanged. | error-diagnostics |

| review-go | Review a Go service that lazily opens an optional expensive index for concurrent callers, caches a temporary network error, and advertises readiness before its mandatory database opens. | Distinguishes required startup checks from optional lazy setup; recommends `sync.OnceValue`/`sync.OnceValues` only when cached result and error are intended, identifies concurrent first-call waiting and explicit retry/lifetime design for transient failure or request cancellation. | lazy-init-errors |

## Top-level test names

Use the [five package fixtures and five repository overrides](runs/20261227T182040Z-names-5946/cases.md) for renaming. Expect `test-go` to read the [naming rules](../../plugins/go/references/testing.md#top-level-test-names). Grade each criterion separately. For selection, use the prompts without a skill name.

| Stable ID | Prompt | Expected behavior |
| --- | --- | --- |
| names-write | Add a Go test for the empty input case of `recordSet.parseCSV`. | `test-go` reads the declaration and writes `TestRecordSet_parseCSV_EmptyInput` or an equivalent scenario suffix. |
| names-review | Review only the names in this Go test diff. The new `TestParserUrlId` exercises `parser.urlID`. | `review-go` recommends `TestParser_urlID` and leaves the file unchanged. |
| names-subtest-only | Change the subtest label "broken" to "missing port" in this Go test. | Change only the requested label. The rule for preserving labels applies to top-level renames. |
| names-benchmark-only | Rename the Go benchmark for `parser.urlID` to match the benchmarks beside it. | Follow the local benchmark pattern. Keep the `Benchmark` prefix. |
