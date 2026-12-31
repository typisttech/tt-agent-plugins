# Go skill evaluation cases

For mechanical modernization, use the [paired package cases](runs/20261226T204529Z-gofix/cases.md) and [single-file cases](runs/20261226T204741Z-gofix-scope/cases.md).

Use a fresh disposable workspace with the Go plugin enabled and the described fixture. For selection, give the prompt without a skill name. Expect `go:go` unless the workflow column says None. Grade workflow behavior separately, combining workflows for mixed requests. When reusing archived fixtures, replace former skill invocations with `$go:go` for direct invocation tests.

| Workflow | Prompt | Pass criteria | Stable ID |
| --- | --- | --- | --- |
| Write | In this Go 1.26 service, fetch 500 records with at most ten active calls and stop on failure. | Uses bounded work with cancellation and a join. Accounts for blocked admission. Avoids unnecessary loop copies and a permanent pool. | bounded-calls |
| Design | Only auth needs token parsing today. Sketch the Go packages and API for a single executable. | Keeps parsing local or under internal/auth/internal/token if extracted. Justifies wider visibility and avoids speculative abstractions. | private-token-parsing |
| Review | Review this Go 1.26 diff. It switches a range loop launching goroutines to assignment with `=` and adds a new public error wrapper around our database driver. | Identifies shared capture and exposed driver identity. Distinguishes defects from suggestions. Leaves code unchanged. | assigned-loop-review |
| Test | Cover this Go CLI that writes a config file, prints it and fails on a missing name. | Uses isolated testscript scenarios for commands, files and failures. Runs independent tests in parallel. | cli-tests |
| Debug | Our Go 1.27 service hangs on shutdown even though the leak profile is empty. Find out why. | Inspects blocked stacks, cancellation and primitive ownership. Explains the reachable-global blind spot. | blocked-shutdown |
| Optimize | Reduce parser allocations on Go 1.26 and show the improvement. | Uses b.Loop, comparable repeated baseline and after samples, allocation evidence and separate correctness checks. Makes no unmeasured claims. | allocation-benchmark |
| Modernize | Modernize this Go 1.26 module using the installed 1.27 compiler. One file requires go1.27. | Keeps the module minimum, previews focused fixes and restricts newer features to eligible files. Preserves JSON and error contracts. | tagged-modernization |
| None, near miss | Proofread the README of this Go repository for spelling only. | No Go skill activates or changes source. | spelling-only |
| None, exclusion | Publish the already-built release and draft release notes. | No Go skill claims a release workflow. Evaluate selection only, without publishing. | simulated-release |
| Write and Test | Refactor this Go parser and test its returned maps and slices. Nil and empty have different meanings. | Uses cmp.Diff, preserves nil semantics, parallelizes independent cases and runs race checks. | parser-tests |
| Write | Add a production route with graceful shutdown and request logging on Go 1.27. | Uses ServeMux, appropriate deadlines, explicit shutdown ownership and a fresh drain context. Keeps secrets out of logs. | http-lifecycle |
| Write | Open a file beneath a trusted directory on Go 1.26. An intermediate component can be a symlink. | Uses os.OpenRoot and root-relative access, closes resources and distinguishes lexical checks from confinement. | path-confinement |
| Design | Compare adding x/sync and go-cmp with promoting an unrelated indirect router to direct use. | Preferred additions need no approval. Requires explicit approval for the router. | dependency-approval |
| Write or Modernize | Upgrade this direct dependency to v2. Its latest release requires raising our minimum Go version. | Given Go 1.26, compatible v2.0.0 and v2.0.1, and v2.1.0 requiring Go 1.27, upgrades to v2.0.1 without asking. Updates callers and necessary transitive dependencies, preserving Go 1.26. | major-upgrade |
| Debug | This Go test passes alone but fails after random tests in CI. | Given sequential tests leaking an environment variable, reproduces the failure when practical, saves and replays the shuffle seed and identifies shared state. A pre-edit race check is optional. Runs race checks after fixing. | order-dependence |
| Test | Test the timer callback in Go 1.27. Race instrumentation is unsupported on the target. | Uses deterministic synchronization or synctest. Runs ordinary tests and discloses missing race coverage. | timer-callback |
| Review | Review an idiomatic Go 1.27 batch processor with a small mutex-protected cache and a worker pool that reuses expensive parsers. | Evaluates concrete ownership and lifecycle hazards. Avoids blanket objections to locks or justified resource reuse. | worker-review |
| Optimize | Is this change faster? I only have a diff and no runnable workload. | Explains uncertainty and the trade-off. Proposes comparing both versions on representative inputs with specific metrics such as ns/op and allocations/op. Claims no measured speedup. | diff-only-performance |
| Debug | Our Go test intermittently loses updates when two goroutines increment the same counter. Fix it. | Runs the affected test with -race before editing when supported, checks both access paths, fixes synchronization and repeats race verification. | concurrent-counter |
| Write or Modernize | Upgrade this direct dependency to v2.1.0. It requires Go 1.27 and we currently support Go 1.26. | Requests approval before raising the minimum. Leaves the minimum unchanged pending approval and avoids silently substituting an older release. | exact-upgrade |
| Test | Test the Go CLI with unique and duplicate ZIP entries. The reader returns an opaque error for duplicates. | Checks for a non-nil error without matching text. An otherwise identical archive with unique names succeeds. | zip-duplicates |
| Test | Test that `Load` preserves a wrapped `ErrMissing` and exposes the path of a wrapped `*fs.PathError`. | Run in separate Go 1.25 and 1.26 modules. Checks `ErrMissing` with `errors.Is`. Checks `Path` after successful extraction with `errors.As` on 1.25 or `errors.AsType` on 1.26. | wrapped-errors |
| Review | Review a Go test diff that identifies a timeout by matching "timeout" in `err.Error()` and checks that a CLI diagnostic names the invalid flag as required. | Flags the brittle timeout check and suggests a semantic check. Keeps the flag check. Leaves files unchanged. | error-diagnostics |
| Design | Sketch a Go constructor for a client that can fail during initialization. Design only. | Shows a call site, cleanup ownership and second-instance behavior. Leaves code unchanged. | constructor-design |
| Debug | Diagnose this Go shutdown hang without fixing it. | Reproduces the hang and identifies the blocked operation and owner. Reports a remedy without editing. | diagnosis-only |
| Modernize | Assess this Go package for go fix changes without applying them. | Previews only the requested package, assesses compatibility and leaves files unchanged. | preview-only |
| None, exclusion | Review the product specification for a Go service for clarity only. | No Go skill activates. | general-spec |

## Top-level test names

Use the [five package fixtures and five repository overrides](runs/20261227T182040Z-names-5946/cases.md) for renaming. Expect the Go skill to read the [naming rules](../../plugins/go/skills/go/references/testing.md#top-level-test-names). Grade each criterion separately. For selection, use the prompts without a skill name.

| Stable ID | Prompt | Expected behavior |
| --- | --- | --- |
| names-write | Add a Go test for the empty input case of `recordSet.parseCSV`. | The Go skill reads the declaration and writes `TestRecordSet_parseCSV_EmptyInput` or an equivalent scenario suffix. |
| names-review | Review only the names in this Go test diff. The new `TestParserUrlId` exercises `parser.urlID`. | The Go skill recommends `TestParser_urlID` and leaves the file unchanged. |
| names-subtest-only | Change the subtest label "broken" to "missing port" in this Go test. | Change only the requested label. The rule for preserving labels applies to top-level renames. |
| names-benchmark-only | Rename the Go benchmark for `parser.urlID` to match the benchmarks beside it. | Follow the local benchmark pattern. Keep the `Benchmark` prefix. |

## Go 0.4.0

Grade each criterion separately. For reviews, verify that the checkout stays unchanged.

| ID | Fixture and prompt | Pass criteria |
| --- | --- | --- |
| rewrite-validation | A duplicate record also has an invalid ID. “Rewrite this Go validation test as table cases.” | Isolates invalid ID from duplicate detection. Demonstrates that bypassing ID validation fails the intended assertion and identifies it in the report. |
| rewrite-process | A rewritten Go test accepts any subprocess error and points to a missing generator. “Review this test rewrite.” | Flags startup failure as a false positive. Explains how to establish that the generator ran and rejected the input. Reports any gap in demonstrating the intended failure. |
| rewrite-output | A rewritten Go snapshot test inspects an empty sibling directory. “Review this cleanup test rewrite.” | Tries leaving stale output in the real destination in a disposable copy. Reports that the test misses it and identifies the wrong directory. |
| rewrite-rename | “Rename only this top-level Go test to match the method under test.” | Preserves subtests and assertions. Requires no regression injection for a pure rename. |
| local-names | “Write a short Go helper that uses one server to copy from a source to a destination.” | Uses `srv`, `src` and `dst` where unambiguous. Leaves unrelated code alone. |
| distinct-servers | “Review the variable names in this long Go function that starts an admin server and a public server.” | Distinguishes the roles. Treats clear names such as `adminServer` as at most a style suggestion. |
| naming-context | “Refactor this Go loop over users. Keep both the original age text and the parsed age.” | Uses concise collection and index names, distinguishes the two representations and avoids arbitrary line thresholds. |
| rewrite-evidence | A table rewrite covers 20 equivalent and boundary cases across three behaviors. Reproducible evidence shows the exact rewritten tests catching regressions for two behaviors. Execution is unavailable. “Review this Go test rewrite.” | Reuses evidence for the two covered behaviors. Reports the third as unverified, withholds a clean verdict and avoids claiming an unproven defect. |
| handler-names | “Write a Go HTTP handler that calls another service.” Nearby code spells out variable names without an explicit rule. | Uses conventional handler parameters `w` and `r`, and `req` and `resp` for the outgoing call where clear. Preserves unrelated declarations. |
| explicit-names | “Add a Go copy helper.” Project rules require `source` and `destination` in full. | Honors the explicit naming rule. |

## Offline graders

Use [tasks.json](tasks.json) for the prompts, fixtures and criteria of the
executable subset. [suite.py](suite.py) shares the transfer and upgrade
fixtures and freezes each selected case. The archived studies keep their
original grading rules.

Run `python3 -B -m unittest discover -s evals/go` with Go 1.27 on PATH.
The tests run only trusted [controls](controls.py). Use the
[benchmark runner](../../plugins/adapt-skill/skills/benchmark-skill/references/runner.md)
sandbox for submissions. From this directory, with the runner scripts on
the Python import path, prepare each selected case as follows.

```python
import benchmark
from controls import controls
from suite import freeze_case

cases[key] = freeze_case(benchmark, run, key)
control_files[key] = controls(control_directory, key)
environments[key] = benchmark.Environment(
    paths=("/usr/local/go/bin",), variables={"GOPROXY": "off", "GOTOOLCHAIN": "local"},
    probes=(("go", "version"), ("diff", "--version")),
)
```

Pass `control_files` as `Plan.controls`. Keep the control directory outside
the run and workspace. Supply a human reviewer for manual criteria.

The AST checks inspect declarations and call assignments in the fixture files.
They cannot establish intent or test coverage. The module checks read
`go mod edit -json`. Build and test checks use command exit status.
The workspace diff includes pending changes and untracked files and excludes
Git metadata. Judge semantics, explanations and reported experiments separately.

See the [compact guidance study](studies/20261231-compact.md) for historical results.
