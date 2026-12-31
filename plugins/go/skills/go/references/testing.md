# Go tests

Use testing. Prefer external _test packages for public contracts and same-package tests for private behavior. Avoid test-only exports. Group shared logic in named t.Run subtests. Separate unrelated setup. Scope resources with t.Cleanup, using a fresh deadline since the test context is canceled before cleanup.

Call `t.Parallel()` on independent tests and subtests. Check shared fixtures, loop variables, fixed ports and process state. No parallel ancestors or tests with t.Setenv or t.Chdir.

## Top-level test names

Follow explicit repository rules first. Otherwise inspect the declaration.

- Function → `TestFunction`. Capitalize only its first letter.
- Method → `TestType_method`. Capitalize the receiver type's first letter. Copy the method exactly, including case and initialisms. For example, `policy.keyID` → `TestPolicy_keyID`.
- Use the base name for the ordinary case. For distinct scenarios append an underscore and capitalized MixedCaps suffix.

Preserve subtest labels when renaming top-level tests.

## Test rewrites

For rewrites of existing setup, execution or assertions, demonstrate one regression per distinct behavior. Group equivalent cases. Skip pure formatting and renames.

Inject a focused fault in a disposable copy or replay the rewritten test against a known broken revision. Reviewers may reuse credible evidence for the same tests and behavior. Flag false passes and unrelated failures. For missing evidence, specify the additional fault check and withhold a clean review. Report a gap unless a defect is proven.

Isolate negative cases so another error cannot mask missing validation. Confirm the intended path. Fail separately on setup errors such as a subprocess that never starts.

## Assertions and fixtures

- If only failure is promised check err != nil. Match text only for diagnostics under test. Use errors.Is for sentinels. Extract typed errors with errors.AsType on Go 1.26+, otherwise errors.As.
- Compare simple values directly. Prefer `cmp.Diff(want, got)` from github.com/google/go-cmp/cmp over reflect.DeepEqual for collections and complex values. Use cmpopts.EquateEmpty only by contract. Compare public behavior for private fields.
- Prefer real dependencies. Use minimal fakes or injected functions for external effects and forced failures. Use fs.FS with fstest.MapFS for reads, t.TempDir for OS behavior and real integration tests for library syscalls.
- Keep large fixtures and golden files in testdata/. Update deliberately outside normal runs. Save output via t.ArtifactDir and retain with go test -artifacts.
- For multi-command CLIs register the command with github.com/rogpeppe/go-internal/testscript. Isolate environment and archive fixtures. Assert status, both streams and files. Include `! exec`.

## Time, networks and fuzzing

Synchronize explicitly. In synctest.Test fake time advances when all goroutines are durably blocked. Call synctest.Wait before observing effects. Keep real networking outside. Use httptest.NewRecorder for handlers and a test server's own client. Close bodies.

Seed parser and codec fuzzers with valid, malformed and boundary inputs. Assert invariants such as round trips. Isolate iterations and retain minimized failures.
