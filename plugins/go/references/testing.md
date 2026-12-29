# Go tests

Use `testing`. Exercise public contracts from an external `_test` package when practical. Use same-package tests for private behavior. Avoid exporting identifiers solely for tests. Group cases with shared logic in named `t.Run` subtests. Separate unrelated setup. Scope cleanup with `t.Cleanup`, including resources shared with parallel subtests.

Call `t.Parallel()` for genuinely independent tests and subtests. Check shared mutable fixtures, fixed ports, process state and shared loop variables. Avoid parallel tests or parallel ancestors with `t.Setenv` or `t.Chdir`. The test context is canceled before cleanup. Give cleanup its own deadline if it needs a live context.

## Top-level test names

For top-level tests in `*_test.go`, follow explicit repository naming rules first. Otherwise, look up the declaration under test.

- For a function, use `TestFunction`. Capitalize the first letter of the function name.
- For a method, use `TestType_method`. Capitalize the first letter of the receiver type. Copy the method name exactly, including initialisms. For example, use `TestPolicy_keyID` for `policy.keyID`.
- For a scenario, append an underscore and a MixedCaps suffix that starts with a capital letter.

When renaming top-level tests, preserve existing subtest names.

## Assertions and fixtures

If the API promises only that the operation fails, check `err != nil`. Match error text only when the diagnostic itself is under test.

Use `errors.Is` for sentinels. For typed errors, use `errors.AsType` if the module requires Go 1.26 or later. Otherwise use `errors.As`.

Compare simple comparable values directly. Prefer `github.com/google/go-cmp/cmp` for slices, maps and complex structures. Avoid `reflect.DeepEqual`.

```go
if diff := cmp.Diff(want, got); diff != "" {
    t.Errorf("response (-want +got):\n%s", diff)
}
```

Nil and empty collections differ by default. Use `cmpopts.EquateEmpty()` only when the contract equates them. Compare public behavior when private fields would cause a panic.

- Use real dependencies where practical. Choose the simplest meaningful fake, stub or injected function for external effects and forced failures.
- Use `io/fs.FS` for read-only inputs, `testing/fstest.MapFS` for fixtures and `t.TempDir()` for writes, symlinks and OS behavior. Keep a real integration test for library-owned syscalls.
- Store large fixtures and golden files in `testdata/`. Update expectations deliberately outside normal test runs. Write generated output to `t.ArtifactDir()`. Keep it with `go test -artifacts`, otherwise it is temporary.
- For multi-command CLI scenarios use `github.com/rogpeppe/go-internal/testscript`. Register the command under test, isolate the environment, provide archive fixtures and assert exit status, stdout, stderr and resulting files. Include a failing invocation with `! exec`.

## Time, networks and fuzzing

Synchronize explicitly instead of sleeping to guess readiness. Use `synctest.Test` for fake time. Time advances when all goroutines in the bubble are durably blocked. After advancing time, use `synctest.Wait()` before observing effects.

Choose the smallest real boundary that exercises the contract. Test through the composed router with `httptest.NewRecorder` when routing, middleware, authentication, status, headers or wire format matter; use direct handler tests for focused branches. Use `httptest.NewServer` for socket and HTTP client behavior, and end-to-end startup tests for the real process lifecycle. Avoid repeating assertions at every layer. Keep real network I/O outside the bubble. For an in-memory test server use its own client. Close successful response bodies.

Establish actual service readiness with a successful response or an explicitly synchronized listener rather than a log emitted before binding. Bound the wait, surface early serving failures, join started work and preserve useful teardown errors.

For parsers and codecs seed `F.Fuzz` with valid, malformed and boundary inputs. Assert meaningful invariants such as canonical round trips. Keep each invocation independent. Run e.g. `go test -fuzz='^FuzzParse$' -fuzztime=15s ./parser`. Retain minimized failures as regression inputs.
