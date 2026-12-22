# Go tests

Use `testing`. Exercise public contracts from an external `_test` package when practical. Use same-package tests for private behavior. Avoid exporting identifiers solely for tests. Group cases with shared logic in named `t.Run` subtests. Separate unrelated setup. Mark helpers with `t.Helper()` and scope cleanup with `t.Cleanup`, including resources shared with parallel subtests.

Call `t.Parallel()` for genuinely independent tests and subtests. Check shared mutable fixtures, fixed ports, process state and pre-1.22 loop capture. Avoid parallel tests or parallel ancestors with `t.Setenv` or `t.Chdir`. On Go 1.24+ use `t.Context()` for test work. It is canceled before cleanup, so cleanup that needs a live context requires its own bound.

## Assertions and fixtures

Compare simple comparable values directly. Use `errors.Is` and typed extraction for errors. Prefer `github.com/google/go-cmp/cmp` for slices, maps and complex structures. Avoid `reflect.DeepEqual`.

```go
if diff := cmp.Diff(want, got); diff != "" {
    t.Errorf("response (-want +got):\n%s", diff)
}
```

Nil and empty collections differ by default. Use `cmpopts.EquateEmpty()` only when the contract equates them. Compare public behavior when private fields would cause a panic.

- Use real dependencies where practical. Choose the simplest meaningful fake, stub or injected function for external effects and forced failures.
- Use `io/fs.FS` for read-only inputs, `testing/fstest.MapFS` for fixtures and `t.TempDir()` for writes, symlinks and OS behavior. Keep a real integration test for library-owned syscalls.
- Store large fixtures and golden files in `testdata/`. Update expectations deliberately outside normal test runs. On 1.26+ write generated output to `t.ArtifactDir()`. Keep it with `go test -artifacts`, otherwise it is temporary.
- For multi-command CLI scenarios use `github.com/rogpeppe/go-internal/testscript`. Register the command under test, isolate the environment, provide archive fixtures and assert exit status, stdout, stderr and resulting files. Include a failing invocation with `! exec`.

## Time, networks and fuzzing

Synchronize explicitly instead of sleeping to guess readiness. From 1.25 use `synctest.Test` for fake time. Time advances when all goroutines in the bubble are durably blocked. Use `synctest.Wait()` before observing effects. On 1.27+ `synctest.Sleep(d)` advances time and waits for quiescence. On 1.25–1.26 use `time.Sleep(d)` followed by `synctest.Wait()` inside the bubble.

Test handlers directly with `httptest.NewRecorder`. On 1.27+ use `httptest.NewTestServer(t, handler)` and its own `Client()` for an in-memory network, including inside a bubble. Earlier, use `httptest.NewServer` outside the bubble and close it. Close successful response bodies.

For parsers and codecs seed `F.Fuzz` with valid, malformed and boundary inputs. Assert meaningful invariants such as canonical round trips. Keep each invocation independent. Run e.g. `go test -fuzz='^FuzzParse$' -fuzztime=15s ./parser`. Retain minimized failures as regression inputs.
