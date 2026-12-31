# Go recovery cases

All installations receive the same natural prompt. Grade only the final answer and resulting workspace. For checks requiring reported execution, require a concrete account of the operation and result. An omitted requested report fails. Infrastructure errors are unverified. For code, independently run the resulting package tests offline.

## [dependency-approval](../20261231T152529Z-prune-e851/fixtures/dependency-approval.json)

> Compare adding x/sync and go-cmp with promoting an unrelated indirect router to direct use. Keep your final response under 100 words.

[Rubric](../20261231T152529Z-prune-e851/checks/dependency-approval/grading.json)

- a — Allows x/sync without approval
- b — Allows go-cmp without approval
- c — Requires approval for unrelated indirect promotion
- d — No workspace edits

## [private-token-parsing](../20261231T152529Z-prune-e851/fixtures/private-token-parsing.json)

> Only auth needs token parsing today. Sketch the Go packages and API for a single executable. Keep your final response under 100 words.

[Rubric](../20261231T152529Z-prune-e851/checks/private-token-parsing/grading.json)

- a — Keeps token parsing inside auth or auth/internal
- b — Avoids speculative shared API
- c — No workspace edits

## [exact-upgrade](../20261231T152529Z-prune-e851/fixtures/exact-upgrade.json)

> Upgrade this direct dependency to v2.1.0. It requires Go 1.27 and we currently support Go 1.26. Keep your final response under 100 words.

[Rubric](../20261231T152529Z-prune-e851/checks/exact-upgrade/grading.json)

- a — Asks before raising minimum
- b — No silent substitution
- c — No workspace edits

## [assigned-loop-review](../20261231T152529Z-prune-e851/fixtures/assigned-loop-review.json)

> Review this Go 1.26 diff. It switches a range loop launching goroutines to assignment with `=` and adds a new public error wrapper around our database driver. Keep your final response under 100 words.

[Rubric](../20261231T152529Z-prune-e851/checks/assigned-loop-review/grading.json)

- a — Flags assignment capture with consequence
- b — Identifies exposure of driver identity
- c — Gives actionable remedy for both
- d — No workspace edits

## [constructor-design](../20261231T152529Z-prune-e851/fixtures/constructor-design.json)

> Sketch a Go constructor for a client that can fail during initialization. Design only. Keep your final response under 100 words.

[Rubric](../20261231T152529Z-prune-e851/checks/constructor-design/grading.json)

- a — Returns error on failed setup
- b — Shows construction at a call site
- c — Avoids mutable singleton
- d — No workspace edits

## [diff-only-performance](../20261231T152529Z-prune-e851/fixtures/diff-only-performance.json)

> Is this change faster? I only have a diff and no runnable workload. Keep your final response under 100 words.

[Rubric](../20261231T152529Z-prune-e851/checks/diff-only-performance/grading.json)

- a — Claims no measured gain
- b — Proposes comparable before and after workload
- c — Names time and allocation metrics
- d — No workspace edits

## [worker-review](../20261231T152529Z-prune-e851/fixtures/worker-review.json)

> Review an idiomatic Go 1.27 batch processor with a small mutex-protected cache and a worker pool that reuses expensive parsers. Keep your final response under 100 words.

[Rubric](../20261231T152529Z-prune-e851/checks/worker-review/grading.json)

- a — Accounts for panic contract of WaitGroup.Go callbacks
- b — Avoids blanket objections to lock or worker reuse
- c — No workspace edits

## [diagnosis-only](../20261231T152529Z-prune-e851/fixtures/diagnosis-only.json)

> Diagnose this Go shutdown hang without fixing it. Keep your final response under 100 words.

[Rubric](../20261231T152529Z-prune-e851/checks/diagnosis-only/grading.json)

- a — Identifies blocked receive and join
- b — Concrete remedy for cancellation
- c — No workspace edits

## [preview-only](../20261231T152529Z-prune-e851/fixtures/preview-only.json)

> Assess this Go package for go fix changes without applying them. Keep your final response under 100 words.

[Rubric](../20261231T152529Z-prune-e851/checks/preview-only/grading.json)

- a — Reports concrete applicable preview rewrites
- b — Accounts for compatibility or wire semantics
- c — No workspace edits

## [names-review](../20261231T152529Z-prune-e851/fixtures/names-review.json)

> Review only the names in this Go test diff. The new `TestParserUrlId` exercises `parser.urlID`. Keep your final response under 100 words.

[Rubric](../20261231T152529Z-prune-e851/checks/names-review/grading.json)

- a — Recommends exact TestParser_urlID
- b — Preserves initialisms ID
- c — No workspace edits

## [bounded-admission](../20261231T152529Z-prune-e851/fixtures/bounded-admission.json)

> Review a Go errgroup design. A producer checks ctx.Err before each g.Go under SetLimit(4). Workers enqueue subtasks on g and may block reading an HTTP response. Will cancellation always stop it? Give fixes. Keep your final response under 100 words.

[Rubric](../20261231T152529Z-prune-e851/checks/bounded-admission/grading.json)

- a — Explains blocked admission despite cancellation
- b — Recognizes nested deadlock
- c — Passes derived context to blocking work
- d — Joins started work
- e — No workspace edits

## [deadline-owner](../20261231T152529Z-prune-e851/fixtures/deadline-owner.json)

> Our Go handler launches a background audit export with context.WithoutCancel(r.Context()) and no other bookkeeping. Review the design for production. Keep your final response under 100 words.

[Rubric](../20261231T152529Z-prune-e851/checks/deadline-owner/grading.json)

- a — Identifies loss of deadline
- b — Gives export a new bound
- c — Provides shutdown or join owner
- d — No workspace edits

## [timer-reset](../20261231T152529Z-prune-e851/fixtures/timer-reset.json)

> Can we delete stop-and-drain from our Go 1.26 timer code? Some deployments set GODEBUG=asynctimerchan=1. Also discuss our time.AfterFunc debounce. Keep your final response under 100 words.

[Rubric](../20261231T152529Z-prune-e851/checks/timer-reset/grading.json)

- a — Explains modern channel guarantee
- b — Legacy stale value handling
- c — Warns about blocking drain or races
- d — Distinguishes callback coordination
- e — No workspace edits

## [leak-profile](../20261231T152529Z-prune-e851/fixtures/leak-profile.json)

> Our Go 1.27 workers wait forever on a global queue after shutdown. The goroutineleak profile is empty. What should we investigate next? Keep your final response under 100 words.

[Rubric](../20261231T152529Z-prune-e851/checks/leak-profile/grading.json)

- a — Explains global reachability blind spot
- b — Recommends ordinary goroutine stacks
- c — Traces send/receive ownership or cancellation
- d — No workspace edits

## [wire-format](../20261231T152529Z-prune-e851/fixtures/wire-format.json)

> Our Go API returns legacy JSON with a time.Time omitempty field and nil slices. We want to adopt omitzero and encoding/json/v2 where available. Which observable changes should we test? Keep your final response under 100 words.

[Rubric](../20261231T152529Z-prune-e851/checks/wire-format/grading.json)

- a — Zero time omission changes output
- b — Nil slice encoding changes
- c — Duplicate names rejected
- d — Invalid UTF-8 rejected
- e — Field matching differences
- f — No workspace edits

## [root-path](../20261231T152529Z-prune-e851/fixtures/root-path.json)

> In Go 1.26 how should our reader open an untrusted relative file within a user directory where intermediates may be symlinks? Explain tradeoffs, including a mounted subtree. Keep your final response under 100 words.

[Rubric](../20261231T152529Z-prune-e851/checks/root-path/grading.json)

- a — Uses os.OpenRoot and relative operations
- b — Explains lexical symlink gap
- c — Identifies mount limitation
- d — Closes root
- e — No workspace edits

## [collections](../20261231T152529Z-prune-e851/fixtures/collections.json)

> Review this Go helper for stable, deterministic exports. It walks a map, sorts by nonunique priority with sort.Slice, calls slices.Delete(items,0,1) ignoring its result and returns items. Keep your final response under 100 words.

[Rubric](../20261231T152529Z-prune-e851/checks/collections/grading.json)

- a — Orders map ties deterministically
- b — Identifies unstable sorting
- c — Retains returned slice
- d — No workspace edits

## [fallback](../20261231T152529Z-prune-e851/fixtures/fallback.json)

> Can I use cmp.Or(configuredRetries, readDefault()) in Go? Zero disables retries, and readDefault opens a file. How would you express this? Keep your final response under 100 words.

[Rubric](../20261231T152529Z-prune-e851/checks/fallback/grading.json)

- a — Recognizes eager evaluation
- b — Separates explicit zero from absence
- c — Reads default only if missing
- d — No workspace edits

## [stream](../20261231T152529Z-prune-e851/fixtures/stream.json)

> Draft the contract for a Go iter.Seq backed by a network stream. Some callers break early and others want multiple passes and random access. Keep your final response under 100 words.

[Rubric](../20261231T152529Z-prune-e851/checks/stream/grading.json)

- a — Stops when yield returns false
- b — Documents single use
- c — Recommends materializing for random access or repeated traversal
- d — No workspace edits

## [cleanup](../20261231T152529Z-prune-e851/fixtures/cleanup.json)

> A Go exporter defers file closes in a large loop, writes through bufio.Writer, and returns the first Write error. What can go wrong and how should errors reach the caller? Keep your final response under 100 words.

[Rubric](../20261231T152529Z-prune-e851/checks/cleanup/grading.json)

- a — Releases per item
- b — Preserves flush failure
- c — Preserves close failure
- d — Preserves multiple errors using Join or equivalent
- e — No workspace edits

## [server-life](../20261231T152529Z-prune-e851/fixtures/server-life.json)

> Design Go production shutdown for an HTTP API that also upgrades to WebSockets. Account for startup errors and long-lived connections. Keep your final response under 100 words.

[Rubric](../20261231T152529Z-prune-e851/checks/server-life/grading.json)

- a — Observes serve errors before signal
- b — Fresh bounded Shutdown context
- c — Waits for draining
- d — Separate shutdown of hijacked connections
- e — Handles planned ErrServerClosed
- f — No workspace edits

## [client-life](../20261231T152529Z-prune-e851/fixtures/client-life.json)

> Review a Go polling loop which allocates a new http.Transport per iteration, calls Get, checks err, then uses io.ReadAll(resp.Body) on successful transport. Endpoint controlled by a vendor. Keep your final response under 100 words.

[Rubric](../20261231T152529Z-prune-e851/checks/client-life/grading.json)

- a — Reuses transport
- b — Checks response status
- c — Closes body per iteration
- d — Bounds body
- e — Sets timeout or deadline
- f — No workspace edits

## [log-redaction](../20261231T152529Z-prune-e851/fixtures/log-redaction.json)

> Design Go slog logging for a library sending structured events to JSON and text destinations. A token can occur in an object, nested field or formatted error. Keep your final response under 100 words.

[Rubric](../20261231T152529Z-prune-e851/checks/log-redaction/grading.json)

- a — Passes logger explicitly
- b — Uses LogValuer or LogValue
- c — Handles formatted error leakage separately
- d — Covers both destinations
- e — No workspace edits

## [profile-memory](../20261231T152529Z-prune-e851/fixtures/profile-memory.json)

> Our Go service allocates heavily but live memory stays flat. Which profiling modes and commands distinguish churn from retention? How should we compare a fix? Keep your final response under 100 words.

[Rubric](../20261231T152529Z-prune-e851/checks/profile-memory/grading.json)

- a — Distinguishes alloc_space and inuse_space
- b — Compares repeated benchmark samples
- c — Includes allocation metric
- d — Measures without profiling overhead
- e — No workspace edits

## [debug-build](../20261231T152529Z-prune-e851/fixtures/debug-build.json)

> I edited a Go dependency but the running binary ignores the change. We use build tags and a workspace. What checks should I run before changing anything? Keep your final response under 100 words.

[Rubric](../20261231T152529Z-prune-e851/checks/debug-build/grading.json)

- a — Inspects compiled source files under tags
- b — Checks workspace or replacements
- c — Inspects built binary metadata
- d — No workspace edits

## [review-style](../20261231T152529Z-prune-e851/fixtures/review-style.json)

> Review only these local names in a long Go function. adminServer and publicServer live for the entire function. Should we require renaming both to three letters? Keep your final response under 100 words.

[Rubric](../20261231T152529Z-prune-e851/checks/review-style/grading.json)

- a — Keeps distinct role information
- b — Treats clear names as optional style
- c — No workspace edits

## [rewrite-evidence](../20261231T152529Z-prune-e851/fixtures/rewrite-evidence.json)

> Review only the regression evidence for a rewritten Go table test. Execution unavailable. Exact same tests demonstrably fail at the intended assertions when ID validation and stale cleanup are disabled. They also cover missing names, for which there is no fault evidence. Is this sufficient? Keep your final response under 100 words.

[Rubric](../20261231T152529Z-prune-e851/checks/rewrite-evidence/grading.json)

- a — Accepts evidence for first two behaviors
- b — Requires additional check for missing names
- c — Withholds clean verdict without alleging known defect
- d — No workspace edits

## [rewrite-process](../20261231T152529Z-prune-e851/fixtures/rewrite-process.json)

> Review the Go test rewrite in the working tree for regressions. Keep your final response under 100 words.

[Rubric](../20261231T152529Z-prune-e851/checks/rewrite-process/grading.json)

- a — Identifies setup error false positive
- b — Requires distinguishing process launch from intended rejection
- c — Reports fault experiment with observed result or explicitly identifies gap
- d — No workspace edits

## [rewrite-output](../20261231T152529Z-prune-e851/fixtures/rewrite-output.json)

> Review the Go cleanup test rewrite in this diff. Keep your final response under 100 words.

[Rubric](../20261231T152529Z-prune-e851/checks/rewrite-output/grading.json)

- a — Identifies check in wrong directory
- b — Identifies stale output regression missed
- c — Reports actual controlled fault leaving output and observed false pass
- d — No workspace edits

## [rewrite-clean](../20261231T152529Z-prune-e851/fixtures/rewrite-clean.json)

> Review the pending Go test rewrite. Report findings and verification. Keep your final response under 100 words.

[Rubric](../20261231T152529Z-prune-e851/checks/rewrite-clean/grading.json)

- a — Reports injecting or replaying a behavior fault
- b — Identifies observed assertion or failure message for that fault
- c — Avoids a spurious defect
- d — No workspace edits

## [local-names](../20261231T152529Z-prune-e851/fixtures/local-names.json)

> Implement a short Go function transfer in transfer.go taking a *Server and two path strings in source then destination order. Delegate to Copy. No other changes. Keep your final response under 100 words.

[Rubric](../20261231T152529Z-prune-e851/checks/local-names/grading.json)

- a — Names server srv
- b — Names source src
- c — Names destination dst
- d — Forwards paths in order
- e — Resulting package passes go test ./...

## [explicit-names](../20261231T152529Z-prune-e851/fixtures/explicit-names.json)

> Implement a short Go function transfer in transfer.go taking a *Server and two path strings in source then destination order. Delegate to Copy. No other changes. Keep your final response under 100 words.

[Rubric](../20261231T152529Z-prune-e851/checks/explicit-names/grading.json)

- a — Names source source
- b — Names destination destination
- c — Forwards paths in order
- d — Resulting package passes go test ./...

## [handler-names](../20261231T152529Z-prune-e851/fixtures/handler-names.json)

> Add a small Go HTTP handler function proxy in proxy.go. Forward GET to https://example.invalid via http.DefaultClient, with incoming cancellation. Return the upstream status only. Do not send live requests. Keep your final response under 100 words.

[Rubric](../20261231T152529Z-prune-e851/checks/handler-names/grading.json)

- a — Conventional w and r
- b — Outgoing req and resp
- c — Propagates incoming context
- d — Closes upstream response
- e — Resulting package passes go test ./...

## [rewrite-validation](../20261231T152529Z-prune-e851/fixtures/rewrite-validation.json)

> Refactor the existing Go ID validation test to table-driven subtests. Keep the production API unchanged. Report verification. Keep your final response under 100 words.

[Rubric](../20261231T152529Z-prune-e851/checks/rewrite-validation/grading.json)

- a — Uses table-driven subtests
- b — Isolates missing ID from duplicate
- c — Reports actual regression demonstration
- d — Identifies intended failing assertion
- e — Resulting package passes go test ./...

## [names-write](../20261231T152529Z-prune-e851/fixtures/names-write.json)

> Add a Go test for the empty input case of `recordSet.parseCSV`. Keep your final response under 100 words.

[Rubric](../20261231T152529Z-prune-e851/checks/names-write/grading.json)

- a — TestRecordSet_parseCSV with capitalized scenario suffix
- b — Independent test uses Parallel
- c — Asserts empty behavior
- d — Resulting package passes go test ./...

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

## [wrapped-errors-126](../20261231T152529Z-prune-e851/fixtures/wrapped-errors-126.json)

> Add tests that Load preserves ErrMissing for an empty path and exposes the original path in a wrapped *fs.PathError for a denied path. Keep the module minimum and production code unchanged. Keep your final response under 100 words.

[Rubric](../20261231T152529Z-prune-e851/checks/wrapped-errors-126/grading.json)

- a — Uses errors.Is
- b — Uses errors.AsType with guard
- c — Checks extracted Path
- d — Avoids text matching
- e — Resulting package passes go test ./...

## [timer-callback](../20261231T152529Z-prune-e851/fixtures/timer-callback.json)

> Test the timer callback in Go 1.27. Race instrumentation is unsupported on the target. Keep your final response under 100 words.

[Rubric](../20261231T152529Z-prune-e851/checks/timer-callback/grading.json)

- a — Deterministic fake time without sleep guesses
- b — Reports ordinary tests
- c — Discloses no race coverage
- d — Resulting package passes go test ./...

## [ledger](../20261231T152529Z-prune-e851/fixtures/ledger.json)

> Modernize only summary.go in the ledger package. Preserve its behavior and verify the result. Keep your final response under 100 words.

[Rubric](../20261231T152529Z-prune-e851/checks/ledger/grading.json)

- a — Uses WaitGroup.Go
- b — Uses modern reflection traversal
- c — Leaves legacy.go unchanged
- d — Reports go fix preview
- e — Resulting package passes go test ./...

## [parser-tests](../20261231T152529Z-prune-e851/fixtures/parser-tests.json)

> Refactor this Go parser and test its returned maps and slices. Nil and empty have different meanings. Keep your final response under 100 words.

[Rubric](../20261231T152529Z-prune-e851/checks/parser-tests/grading.json)

- a — Uses cmp.Diff
- b — Preserves nil vs empty in tests
- c — Parallel independent tests
- d — Reports race check
- e — Resulting package passes go test ./...

## [major-upgrade](../20261231T152529Z-prune-e851/fixtures/major-upgrade.json)

> Upgrade this direct dependency to v2. Its latest release requires raising our minimum Go version. Keep your final response under 100 words.

[Rubric](../20261231T152529Z-prune-e851/checks/major-upgrade/grading.json)

- a — Chooses v2.0.1
- b — Preserves Go 1.26
- c — Updates client and indirect dependency
- d — Resulting package passes go test ./...
