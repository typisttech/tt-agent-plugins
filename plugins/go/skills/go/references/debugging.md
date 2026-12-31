# Go diagnostics

Capture command, input, failure, environment and reproducibility first. Minimize the failing scope. Check compiled files under original tags and trace the exact branch before blaming caches. Verify versions against the minimum toolchain.

- Dependencies → `go list -m all` and `go mod why -m example.org/module`.
- Caching → `go test -race -count=1 ./...`. Require evidence before probing build caches.
- Intermittent → compare focused tests with `go test -shuffle=on -count=10 ./pkg`. Save and replay with `-shuffle=<seed>`. Check globals, fixtures, leaked workers and timing.
- Plausible race → run -race before edits. Trace both accesses and goroutine creation to missing synchronization or ownership. Retest under load.
- Hang → collect stacks at bounded timeout. Trace waits including blocked submissions. On Go 1.27+ inspect `pprof.Lookup("goroutineleak")` from runtime/pprof with `WriteTo(w, 1)` when available. Compare stacks across operations even after a clean profile.

Address causes before adjusting retries or timeouts.
