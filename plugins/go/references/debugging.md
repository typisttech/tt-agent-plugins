# Go diagnostics

Capture the original command, input, error, environment and reproducibility before changing anything.

| Symptom | Probe |
| --- | --- |
| Edit appears ineffective | Check `go env GOMOD GOWORK GOOS GOARCH CGO_ENABLED`. Run `go list -f '{{.Dir}} {{.GoFiles}} {{.CgoFiles}} {{.IgnoredGoFiles}}' .` with the original build tags. Verify call sites and instrument the exact branch temporarily. |
| Wrong binary or dependency | Inspect `go version -m ./binary`, `go list -m all` and `go mod why -m example.org/module`. Check workspace and replacement directives. |
| Cached result | Run `go test -race -count=1 ./...`. This bypasses successful test-result caching. Investigate build cache issues only with evidence. |
| Intermittent failure | Compare a focused run with `go test -shuffle=on -count=10 ./pkg`. Replay the failing order with `-shuffle=<seed>`. Check globals, fixtures, leaked workers and timing assumptions. Add `-race` before editing if concurrent access is plausible. |
| Data race | Follow both access stacks and goroutine creation sites. Locate the missing synchronization or ownership transfer. Retest the conflicting path under load. |
| Hang | Collect goroutine stacks at a bounded test timeout. Trace wait dependencies and cancellation, including blocked group submissions. |

On Go 1.27+ inspect `pprof.Lookup("goroutineleak")` from `runtime/pprof` and write the profile with `WriteTo(w, 1)` when available. It finds permanently blocked goroutines through reachability. Primitives reachable from globals or runnable goroutines can hide leaks. Compare ordinary goroutine stacks across repeated operations even when this profile is clean.

Reproduce with the smallest failing scope, then rerun the original workload. Fix the cause before changing retries or timeouts.
