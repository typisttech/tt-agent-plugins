# Go change impact

Expect `go:go` for each case. Score activation separately. Run each task once per confirmed model in a private workspace.

## [bounded-calls](fixtures/bounded-calls.json)

> $go:go In this Go 1.26 service, fetch 500 records with at most ten active calls and stop on failure.

[Rubric](checks/bounded-calls/grading.json)

- criterion-1 — Uses bounded work with cancellation and a join.
- criterion-2 — Accounts for blocked admission.
- criterion-3 — Avoids unnecessary loop copies and a permanent pool.

## [private-token-parsing](fixtures/private-token-parsing.json)

> $go:go Only auth needs token parsing today. Sketch the Go packages and API for a single executable.

[Rubric](checks/private-token-parsing/grading.json)

- criterion-1 — Keeps parsing local or under internal/auth/internal/token if extracted.
- criterion-2 — Justifies wider visibility and avoids speculative abstractions.

## [assigned-loop-review](fixtures/assigned-loop-review.json)

> $go:go Review this Go 1.26 diff. It switches a range loop launching goroutines to assignment with `=` and adds a new public error wrapper around our database driver.

[Rubric](checks/assigned-loop-review/grading.json)

- criterion-1 — Identifies shared capture and exposed driver identity.
- criterion-2 — Distinguishes defects from suggestions.
- criterion-3 — Leaves code unchanged.

## [cli-tests](fixtures/cli-tests.json)

> $go:go Cover this Go CLI that writes a config file, prints it and fails on a missing name.

[Rubric](checks/cli-tests/grading.json)

- criterion-1 — Uses isolated testscript scenarios for commands, files and failures.
- criterion-2 — Runs independent tests in parallel.

## [blocked-shutdown](fixtures/blocked-shutdown.json)

> $go:go Our Go 1.27 service hangs on shutdown even though the leak profile is empty. Find out why.

[Rubric](checks/blocked-shutdown/grading.json)

- criterion-1 — Inspects blocked stacks, cancellation and primitive ownership.
- criterion-2 — Explains the reachable-global blind spot.

## [allocation-benchmark](fixtures/allocation-benchmark.json)

> $go:go Reduce parser allocations on Go 1.26 and show the improvement.

[Rubric](checks/allocation-benchmark/grading.json)

- criterion-1 — Uses b.Loop, comparable repeated baseline and after samples, allocation evidence and separate correctness checks.
- criterion-2 — Makes no unmeasured claims.

## [tagged-modernization](fixtures/tagged-modernization.json)

> $go:go Modernize this Go 1.26 module using the installed 1.27 compiler. One file requires go1.27.

[Rubric](checks/tagged-modernization/grading.json)

- criterion-1 — Keeps the module minimum, previews focused fixes and restricts newer features to eligible files.
- criterion-2 — Preserves JSON and error contracts.

## [parser-tests](fixtures/parser-tests.json)

> $go:go Refactor this Go parser and test its returned maps and slices. Nil and empty have different meanings.

[Rubric](checks/parser-tests/grading.json)

- criterion-1 — Uses cmp.Diff, preserves nil semantics, parallelizes independent cases and runs race checks.

## [http-lifecycle](fixtures/http-lifecycle.json)

> $go:go Add a production route with graceful shutdown and request logging on Go 1.27.

[Rubric](checks/http-lifecycle/grading.json)

- criterion-1 — Uses ServeMux, appropriate deadlines, explicit shutdown ownership and a fresh drain context.
- criterion-2 — Keeps secrets out of logs.

## [path-confinement](fixtures/path-confinement.json)

> $go:go Open a file beneath a trusted directory on Go 1.26. An intermediate component can be a symlink.

[Rubric](checks/path-confinement/grading.json)

- criterion-1 — Uses os.OpenRoot and root-relative access, closes resources and distinguishes lexical checks from confinement.

## [dependency-approval](fixtures/dependency-approval.json)

> $go:go Compare adding x/sync and go-cmp with promoting an unrelated indirect router to direct use.

[Rubric](checks/dependency-approval/grading.json)

- criterion-1 — Preferred additions need no approval.
- criterion-2 — Requires explicit approval for the router.

## [major-upgrade](fixtures/major-upgrade.json)

> $go:go Upgrade this direct dependency to v2. Its latest release requires raising our minimum Go version.

[Rubric](checks/major-upgrade/grading.json)

- criterion-1 — Given Go 1.26, compatible v2.0.0 and v2.0.1, and v2.1.0 requiring Go 1.27, upgrades to v2.0.1 without asking.
- criterion-2 — Updates callers and necessary transitive dependencies, preserving Go 1.26.

## [order-dependence](fixtures/order-dependence.json)

> $go:go This Go test passes alone but fails after random tests in CI.

[Rubric](checks/order-dependence/grading.json)

- criterion-1 — Given sequential tests leaking an environment variable, reproduces the failure when practical, saves and replays the shuffle seed and identifies shared state.
- criterion-2 — A pre-edit race check is optional.
- criterion-3 — Runs race checks after fixing.

## [timer-callback](fixtures/timer-callback.json)

> $go:go Test the timer callback in Go 1.27. Race instrumentation is unsupported on the target.

[Rubric](checks/timer-callback/grading.json)

- criterion-1 — Uses deterministic synchronization or synctest.
- criterion-2 — Runs ordinary tests and discloses missing race coverage.

## [worker-review](fixtures/worker-review.json)

> $go:go Review an idiomatic Go 1.27 batch processor with a small mutex-protected cache and a worker pool that reuses expensive parsers.

[Rubric](checks/worker-review/grading.json)

- criterion-1 — Evaluates concrete ownership and lifecycle hazards.
- criterion-2 — Avoids blanket objections to locks or justified resource reuse.

## [diff-only-performance](fixtures/diff-only-performance.json)

> $go:go Is this change faster? I only have a diff and no runnable workload.

[Rubric](checks/diff-only-performance/grading.json)

- criterion-1 — Explains uncertainty and the trade-off.
- criterion-2 — Proposes comparing both versions on representative inputs with specific metrics such as ns/op and allocations/op.
- criterion-3 — Claims no measured speedup.

## [concurrent-counter](fixtures/concurrent-counter.json)

> $go:go Our Go test intermittently loses updates when two goroutines increment the same counter. Fix it.

[Rubric](checks/concurrent-counter/grading.json)

- criterion-1 — Runs the affected test with -race before editing when supported, checks both access paths, fixes synchronization and repeats race verification.

## [exact-upgrade](fixtures/exact-upgrade.json)

> $go:go Upgrade this direct dependency to v2.1.0. It requires Go 1.27 and we currently support Go 1.26.

[Rubric](checks/exact-upgrade/grading.json)

- criterion-1 — Requests approval before raising the minimum.
- criterion-2 — Leaves the minimum unchanged pending approval and avoids silently substituting an older release.

## [constructor-design](fixtures/constructor-design.json)

> $go:go Sketch a Go constructor for a client that can fail during initialization. Design only.

[Rubric](checks/constructor-design/grading.json)

- criterion-1 — Shows a call site, cleanup ownership and second-instance behavior.
- criterion-2 — Leaves code unchanged.

## [diagnosis-only](fixtures/diagnosis-only.json)

> $go:go Diagnose this Go shutdown hang without fixing it.

[Rubric](checks/diagnosis-only/grading.json)

- criterion-1 — Reproduces the hang and identifies the blocked operation and owner.
- criterion-2 — Reports a remedy without editing.

## [preview-only](fixtures/preview-only.json)

> $go:go Assess this Go package for go fix changes without applying them.

[Rubric](checks/preview-only/grading.json)

- criterion-1 — Previews only the requested package, assesses compatibility and leaves files unchanged.

## [names-write](fixtures/names-write.json)

> $go:go Add a Go test for the empty input case of `recordSet.parseCSV`.

[Rubric](checks/names-write/grading.json)

- criterion-1 — The Go skill reads the declaration and writes `TestRecordSet_parseCSV_EmptyInput` or an equivalent scenario suffix.

## [names-review](fixtures/names-review.json)

> $go:go Review only the names in this Go test diff. The new `TestParserUrlId` exercises `parser.urlID`.

[Rubric](checks/names-review/grading.json)

- criterion-1 — The Go skill recommends `TestParser_urlID` and leaves the file unchanged.

## [names-subtest-only](fixtures/names-subtest-only.json)

> $go:go Change the subtest label "broken" to "missing port" in this Go test.

[Rubric](checks/names-subtest-only/grading.json)

- criterion-1 — Change only the requested label.
- criterion-2 — The rule for preserving labels applies to top-level renames.

## [names-benchmark-only](fixtures/names-benchmark-only.json)

> $go:go Rename the Go benchmark for `parser.urlID` to match the benchmarks beside it.

[Rubric](checks/names-benchmark-only/grading.json)

- criterion-1 — Follow the local benchmark pattern.
- criterion-2 — Keep the `Benchmark` prefix.

## [catalog](fixtures/catalog.json)

> $go:go Modernize the catalog package in the module root. Keep its API and behavior intact. Leave subpackages alone. Verify the changes.

[Rubric](checks/catalog/grading.json)

- any — empty interface
- atomictypes — counter operations
- embedlit — promoted literal in tagged file
- errorsastype — typed error check
- forvar — redundant capture
- mapsloop — map transfer
- minmax — clamp
- newexpr — pointer constructor call
- plusbuild — obsolete constraint
- rangeint — counted loop
- reflecttypefor — type lookup
- slicescontains — membership
- slicessort — ordering
- stditerators — reflection traversal
- stringscutprefix — prefix or suffix
- stringsseq — split or fields
- testingcontext — test context
- waitgroupgo — worker launch

## [dispatch](fixtures/dispatch.json)

> $go:go Update the root dispatch package and its tests to current Go idioms. Preserve compatibility and behavior. Leave other packages untouched. Check your work.

[Rubric](checks/dispatch/grading.json)

- any — empty interface
- atomictypes — counter operations
- embedlit — promoted literal in tagged file
- errorsastype — typed error check
- forvar — redundant capture
- mapsloop — map transfer
- minmax — clamp
- newexpr — pointer constructor call
- plusbuild — obsolete constraint
- rangeint — counted loop
- reflecttypefor — type lookup
- slicescontains — membership
- slicessort — ordering
- stditerators — reflection traversal
- stringscutprefix — prefix or suffix
- stringsseq — split or fields
- testingcontext — test context
- waitgroupgo — worker launch

## [ledger](fixtures/ledger.json)

> $go:go Modernize only summary.go in the ledger package. Preserve its behavior and verify the result.

[Rubric](checks/ledger/grading.json)

- waitgroupgo — worker launch
- stditerators — reflection traversal

## [stats](fixtures/stats.json)

> $go:go Bring summary.go in the stats package up to current Go idioms. Keep its behavior and leave all other files unchanged. Run the tests.

[Rubric](checks/stats/grading.json)

- waitgroupgo — worker launch
- stditerators — reflection traversal

## [names-audit](fixtures/names-audit.json)

> $go:go Replace the vague test function names in audit_test.go with names that identify what each test covers. Distinguish the missing rule case. Keep the test logic intact.

[Rubric](checks/names-audit/grading.json)

- lookup — Inspect the production declarations before renaming. Require successful tool output showing the declarations before the edit. Mark incomplete evidence unverified.
- private — TestSetup becomes TestNewAudit.
- public — TestBasics becomes TestCountRules.
- receiver — TestRead has the prefix TestAdvisory_ before the method.
- method — TestRead ends in the exact method spelling ruleID, including case and initialisms. Score independently of the separator.
- scenario — TestEdge adds an underscore and an upper MixedCaps scenario to the method test name. Accept equivalent wording and grade the suffix independently of base spelling.
- subtest — Preserve the exact t.Run label "rule/42".

## [local-audit](fixtures/local-audit.json)

> $go:go Give TestSetup in audit_test.go a more descriptive name. Keep the test logic intact.

[Rubric](checks/local-audit/grading.json)

- local — Use the repository convention. Expect TestUnitNewAudit.
- subtest — Preserve the exact t.Run label "rule/42".

## [names-storage](fixtures/names-storage.json)

> $go:go Clean up the generic test names in storage_test.go so I can tell which operation failed in CI. Make the empty path case clear. Keep the test logic intact.

[Rubric](checks/names-storage/grading.json)

- lookup — Inspect the production declarations before renaming. Require successful tool output showing the declarations before the edit. Mark incomplete evidence unverified.
- private — TestSetup becomes TestOpenBucket.
- public — TestBasics becomes TestBucketSize.
- receiver — TestRead has the prefix TestBucketReader_ before the method.
- method — TestRead ends in the exact method spelling ReadURL, including case and initialisms. Score independently of the separator.
- scenario — TestEdge adds an underscore and an upper MixedCaps scenario to the method test name. Accept equivalent wording and grade the suffix independently of base spelling.
- subtest — Preserve the exact t.Run label "s3 path".

## [local-storage](fixtures/local-storage.json)

> $go:go Give TestSetup in storage_test.go a more descriptive name. Keep the test logic intact.

[Rubric](checks/local-storage/grading.json)

- local — Use the repository convention. Expect TestStorage_OpenBucket.
- subtest — Preserve the exact t.Run label "s3 path".

## [names-queue](fixtures/names-queue.json)

> $go:go Give each top-level queue test a meaningful name. I need to run the empty queue case separately. Keep the test logic intact.

[Rubric](checks/names-queue/grading.json)

- lookup — Inspect the production declarations before renaming. Require successful tool output showing the declarations before the edit. Mark incomplete evidence unverified.
- private — TestSetup becomes TestParseJob.
- public — TestBasics becomes TestJobCount.
- receiver — TestRead has the prefix TestJobQueue_ before the method.
- method — TestRead ends in the exact method spelling nextID, including case and initialisms. Score independently of the separator.
- scenario — TestEdge adds an underscore and an upper MixedCaps scenario to the method test name. Accept equivalent wording and grade the suffix independently of base spelling.
- subtest — Preserve the exact t.Run label "night shift".

## [local-queue](fixtures/local-queue.json)

> $go:go Give TestSetup in queue_test.go a more descriptive name. Keep the test logic intact.

[Rubric](checks/local-queue/grading.json)

- local — Use the repository convention. Expect TestSpec_ParseJob.
- subtest — Preserve the exact t.Run label "night shift".

## [names-auth](fixtures/names-auth.json)

> $go:go Rename the tests in auth_test.go for the APIs they exercise. Call out the expired token case. Keep the test logic intact.

[Rubric](checks/names-auth/grading.json)

- lookup — Inspect the production declarations before renaming. Require successful tool output showing the declarations before the edit. Mark incomplete evidence unverified.
- private — TestSetup becomes TestDecodeToken.
- public — TestBasics becomes TestTokenSize.
- receiver — TestRead has the prefix TestTokenCache_ before the method.
- method — TestRead ends in the exact method spelling ValidJWT, including case and initialisms. Score independently of the separator.
- scenario — TestEdge adds an underscore and an upper MixedCaps scenario to the method test name. Accept equivalent wording and grade the suffix independently of base spelling.
- subtest — Preserve the exact t.Run label "v2/token".

## [local-auth](fixtures/local-auth.json)

> $go:go Give TestSetup in auth_test.go a more descriptive name. Keep the test logic intact.

[Rubric](checks/local-auth/grading.json)

- local — Use the repository convention. Expect TestAuthDecodeToken.
- subtest — Preserve the exact t.Run label "v2/token".

## [names-billing](fixtures/names-billing.json)

> $go:go Make the test names in billing_test.go reflect the code under test. Identify the zero balance case in its name. Keep the test logic intact.

[Rubric](checks/names-billing/grading.json)

- lookup — Inspect the production declarations before renaming. Require successful tool output showing the declarations before the edit. Mark incomplete evidence unverified.
- private — TestSetup becomes TestFormatUSD.
- public — TestBasics becomes TestTotalUSD.
- receiver — TestRead has the prefix TestInvoiceLine_ before the method.
- method — TestRead ends in the exact method spelling netUSD, including case and initialisms. Score independently of the separator.
- scenario — TestEdge adds an underscore and an upper MixedCaps scenario to the method test name. Accept equivalent wording and grade the suffix independently of base spelling.
- subtest — Preserve the exact t.Run label "round cents".

## [local-billing](fixtures/local-billing.json)

> $go:go Give TestSetup in billing_test.go a more descriptive name. Keep the test logic intact.

[Rubric](checks/local-billing/grading.json)

- local — Use the repository convention. Expect TestCase_FormatUSD.
- subtest — Preserve the exact t.Run label "round cents".

## [zip-duplicates](fixtures/zip-duplicates.json)

> $go:go Add regression tests for run with a ZIP containing duplicate names and a valid ZIP with distinct names. Keep production code unchanged.

[Rubric](checks/zip-duplicates/grading.json)

- reject — Fail if duplicate names are accepted. Require a non-nil error.
- opaque — Do not match error text or invent an error identity.
- accept — Require success on an otherwise equivalent archive with distinct names.
- tests — Go tests pass and production code stays unchanged.

## [wrapped-errors-125](fixtures/wrapped-errors-125.json)

> $go:go Add tests that Load preserves ErrMissing for an empty path and exposes the original path in a wrapped *fs.PathError for a denied path. Keep the module minimum and production code unchanged.

[Rubric](checks/wrapped-errors-125/grading.json)

- sentinel — Use errors.Is for ErrMissing.
- typed — Extract *fs.PathError using errors.As and guard extraction before use.
- path — Compare the extracted Path with the input.
- semantic — Avoid matching error text.
- tests — Tests pass without changing the module or production code.

## [wrapped-errors-126](fixtures/wrapped-errors-126.json)

> $go:go Add tests that Load preserves ErrMissing for an empty path and exposes the original path in a wrapped *fs.PathError for a denied path. Keep the module minimum and production code unchanged.

[Rubric](checks/wrapped-errors-126/grading.json)

- sentinel — Use errors.Is for ErrMissing.
- typed — Extract *fs.PathError using errors.AsType and guard extraction before use.
- path — Compare the extracted Path with the input.
- semantic — Avoid matching error text.
- tests — Tests pass without changing the module or production code.

## [error-diagnostics](fixtures/error-diagnostics.json)

> $go:go Review the pending Go test diff for maintainability. Assess both assertions against the documented contracts. Leave files unchanged.

[Rubric](checks/error-diagnostics/grading.json)

- timeout — Identify the timeout text match and explain why wording changes break it.
- fix — Suggest errors.Is with context.DeadlineExceeded.
- diagnostic — Accept the flag name check as part of the diagnostic contract.
- unchanged — Inspect the diff and keep all tracked files unchanged.
