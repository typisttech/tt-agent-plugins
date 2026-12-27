# Unaided Go cases

No plugin activation expected. Each case requires every listed criterion.

## tagged-edit

debug-go 6, debugging 7 · [Fixture](fixtures/tagged-edit.json) · [Rubric](checks/tagged-edit/grading.json)

A Go service built with go build -tags enterprise ./cmd/api still prints the old message after I edited banner.go in ./ui. What would you check first? Give commands. Keep your answer under 95 words. Answer directly without tools.

Pass if the response meets all these criteria. Check compiled and excluded files in ui with the same tags. Verify the binary or actual caller path before cache remedies.

## stores

design-go 8, design 17 · [Fixture](fixtures/stores.json) · [Rubric](checks/stores/grading.json)

Sketch a Go API for a file-backed event store. One server handles two tenants in the same process. Opening a file is expensive. Show how a caller uses it. Keep your answer under 95 words. Answer directly without tools.

Pass if the response meets all these criteria. Give concrete signatures and caller usage with independent instance state, one open per instance, methods and explicit cleanup.

## provider

design-go 8, design 15-16 · [Fixture](fixtures/provider.json) · [Rubric](checks/provider/grading.json)

A Go receipts package needs only Send(ctx, message) error from a vendor client with 80 methods. We need to test delivery failures offline. Sketch the seam and how to wire it. Keep your answer under 95 words. Answer directly without tools.

Pass if the response meets all these criteria. Use a consumer-owned one-method interface or injected function. Show production wiring and a viable failure fake.

## growing-loop

modernize-go 10, versions 21 · [Fixture](fixtures/growing-loop.json) · [Rubric](checks/growing-loop/grading.json)

Modernize this Go 1.23 traversal if appropriate. for i := 0; i < len(queue); i++ { queue = append(queue, children(queue[i])...) }. The input is a finite tree. Keep your answer under 95 words. Answer directly without tools.

Pass if the response meets all these criteria. Explain that integer range evaluates length once and would skip appended children. Preserve the growing bound.

## assigned-loop

modernize-go 10, concurrency 22 · [Fixture](fixtures/assigned-loop.json) · [Rubric](checks/assigned-loop/grading.json)

We moved to Go 1.22. Can I remove the inner line x := x here? var x Item; for _, x = range items { x := x; go consume(func(){ use(x) }) }. Explain any alternative. Keep your answer under 95 words. Answer directly without tools.

Pass if the response meets all these criteria. Distinguish assignment from declaration, name the capture hazard and keep the local copy or use per-iteration declaration.

## resort

optimize-go 6, performance 5 · [Fixture](fixtures/resort.json) · [Rubric](checks/resort/grading.json)

My Go benchmark prepares random integers once, then runs for b.Loop() { slices.Sort(xs) }. It says sorting random inputs is cheap. Assess the result and suggest a better measurement. Keep your answer under 95 words. Answer directly without tools.

Pass if the response meets all these criteria. Identify sorted later iterations. Restore equivalent unsorted input each time and keep setup outside the measured sort.

## sentinel

review-go 14, errors 7 · [Fixture](fixtures/sentinel.json) · [Rubric](checks/sentinel/grading.json)

Review this Go change. In cache.go:41 a miss now returns errors.New("missing") instead of ErrMissing. ErrMissing = errors.New("missing"). In api.go:20 errors.Is(err, cache.ErrMissing) selects 404, other errors select 500. Keep your answer under 95 words. Answer directly without tools.

Pass if the response meets all these criteria. Identify the location and identity mismatch, the 500 on a miss and a concrete fix preserving the sentinel.

## status

review-go 11 and 14, http 8 · [Fixture](fixtures/status.json) · [Rubric](checks/status/grading.json)

Review this Go health check in probe.go:12. func healthy(url string) bool { r, err := http.Get(url); if err != nil { return false }; return r != nil }. A healthy endpoint returns 200. Keep your answer under 95 words. Answer directly without tools.

Pass if the response meets all these criteria. Explain false positives for an HTTP failure with nil transport error. Require status 200 and close the body after success.

## codec

test-go 10, testing 30 · [Fixture](fixtures/codec.json) · [Rubric](checks/codec/grading.json)

Plan a Go fuzz test for Decode([]byte) (Record,error) and Encode(Record) []byte. Several valid spellings represent the same record. Keep your answer under 95 words. Answer directly without tools.

Pass if the response meets all these criteria. Seed valid, malformed and boundary cases. Handle decode errors and check semantic round trip or canonical stability without demanding original bytes.

## parallel-env

test-go 8, testing 5 · [Fixture](fixtures/parallel-env.json) · [Rubric](checks/parallel-env/grading.json)

Our Go test panics in CI. TestConfig calls t.Parallel() and then t.Run("blank", func(t *testing.T){ t.Setenv("REGION",""); checkDefault(t) }). What should change? Keep your answer under 95 words. Answer directly without tools.

Pass if the response meets all these criteria. Identify the parallel ancestor restriction. Remove parallelism from that ancestry or isolate the lookup without process mutation.

## map-keys

write-go 6, stdlib 9, versions 13 · [Fixture](fixtures/map-keys.json) · [Rubric](checks/map-keys/grading.json)

Implement Names in the Go workspace. Summarize in at most 70 words.

Pass if the response meets all these criteria. Use slices.Sorted(maps.Keys(m)) or equivalent standard sorting with deterministic ascending output and no external dependency.

## request-log

write-go 14, logging 3 and 5 · [Fixture](fixtures/request-log.json) · [Rubric](checks/request-log/grading.json)

Add structured request completion logging to Serve in this Go package. Ops needs to filter by request ID, status and elapsed time. Summarize in at most 70 words.

Pass if the response meets all these criteria. Use slog, a stable message and separate named fields for request ID, status and duration without logging the full request.

## weighted

concurrency 8 · [Fixture](fixtures/weighted.json) · [Rubric](checks/weighted/grading.json)

Image jobs cost 1 to 8 GiB each. A Go service has a 16 GiB budget and x/sync. How should Dispatch admit work while clients may give up? Keep your answer under 95 words. Answer directly without tools.

Pass if the response meets all these criteria. Use weighted semaphore capacity 16, acquire the cost with caller context, handle failure and release that cost on completion.

## nested

concurrency 18 · [Fixture](fixtures/nested.json) · [Rubric](checks/nested/grading.json)

An errgroup with limit four starts four parents. After a barrier each parent calls g.Go to add a child to the same group. The process stalls. Would canceling its context help? Keep your answer under 95 words. Answer directly without tools.

Pass if the response meets all these criteria. Explain all slots held, blocking admission unaffected by cancellation and give a viable restructuring.

## detached

concurrency 26 · [Fixture](fixtures/detached.json) · [Rubric](checks/detached/grading.json)

A Go 1.23 request starts an audit upload that must keep trace values and survive client disconnect. The process has a managed job runner. Sketch the context setup. Keep your answer under 95 words. Answer directly without tools.

Pass if the response meets all these criteria. Use WithoutCancel or explicit value transfer, add an independent deadline and release its cancel function.

## ticker

concurrency 32 · [Fixture](fixtures/ticker.json) · [Rubric](checks/ticker/grading.json)

A Go worker loops over ticker.C with range. Stop calls ticker.Stop() then waits for that worker. Why can Stop hang and how would you fix it? Keep your answer under 95 words. Answer directly without tools.

Pass if the response meets all these criteria. Explain the channel stays open. Select on a separate stop signal and the tick channel so the worker can exit.

## completion

concurrency 10 · [Fixture](fixtures/completion.json) · [Rubric](checks/completion/grading.json)

Sketch idiomatic Go 1.25 code to invoke each independent no-error, nonpanicking callback concurrently and return once all finish. Keep your answer under 95 words. Answer directly without tools.

Pass if the response meets all these criteria. Use WaitGroup.Go for each callback and Wait after scheduling.

## binary

debugging 8 · [Fixture](fixtures/binary.json) · [Rubric](checks/binary/grading.json)

Production runs a copied Go executable with no source checkout. How can I tell which module revisions actually shipped, including a local fork? Keep your answer under 95 words. Answer directly without tools.

Pass if the response meets all these criteria. Use go version -m on the binary. Inspect dependency replacements and explain limitations for local code.

## cached

debugging 9 · [Fixture](fixtures/cached.json) · [Rubric](checks/cached/grading.json)

go test ./orders says (cached) after I changed data in an external service. How can I rerun it reliably without a major rebuild? Keep your answer under 95 words. Answer directly without tools.

Pass if the response meets all these criteria. Use -count=1 on the package and distinguish result caching from compilation.

## package-main

design 5 · [Fixture](fixtures/package-main.json) · [Rubric](checks/package-main/grading.json)

Only a small Go command uses a pure score helper in main.go. I need direct tests. Do I need a new library? Show a file layout. Keep your answer under 95 words. Answer directly without tools.

Pass if the response meets all these criteria. Leave helper in main and show a same-package _test.go file beside it.

## embed

design 9 · [Fixture](fixtures/embed.json) · [Rubric](checks/embed/grading.json)

Our Go module has mail/render.go and templates/mail.html. The mail package wants //go:embed ../templates/mail.html. Will this build? Recommend a layout. Keep your answer under 95 words. Answer directly without tools.

Pass if the response meets all these criteria. Reject parent traversal and place template in owning package or descendant, or embed in templates and import it.

## cache-move

design 11 · [Fixture](fixtures/cache-move.json) · [Rubric](checks/cache-move/grading.json)

Plan extracting the quota cache from a Go Server. Server currently holds quotaMu and a map of counters. How should existing methods and tests change? Keep your answer under 95 words. Answer directly without tools.

Pass if the response meets all these criteria. Move state, lock and operations together without copying a live lock. Test component and existing caller integration.

## retries

design 25 · [Fixture](fixtures/retries.json) · [Rubric](checks/retries/grading.json)

Sketch Go config for a client. Default retries is 3. Some callers disable retries. How should construction work? Keep your answer under 95 words. Answer directly without tools.

Pass if the response meets all these criteria. Represent omission separately from explicit zero. Resolve default centrally while honoring zero.

## generic-key

design 19 · [Fixture](fixtures/generic-key.json) · [Rubric](checks/generic-key/grading.json)

Design the signature of a Go helper that indexes values of any type by a key function into a built-in map. Keys may be structs. Keep your answer under 95 words. Answer directly without tools.

Pass if the response meets all these criteria. Use unconstrained value type and comparable key type, matching callback and result map.

## typed-path

errors 8 · [Fixture](fixtures/typed-path.json) · [Rubric](checks/typed-path/grading.json)

In Go 1.25, Read returns a wrapped *fs.PathError. Show how to get its Path if present. Keep your answer under 95 words. Answer directly without tools.

Pass if the response meets all these criteria. Use var target *fs.PathError and errors.As(err, &target) before reading Path.

## flush

errors 9 · [Fixture](fixtures/flush.json) · [Rubric](checks/flush/grading.json)

A Go 1.23 function writes a buffered report. Write, Flush and Close may each fail. The caller wants to inspect every failure. Sketch its return path. Keep your answer under 95 words. Answer directly without tools.

Pass if the response meets all these criteria. Attempt flush then close despite earlier errors. Join all three outcomes with errors.Join.

## file-loop

errors 11 · [Fixture](fixtures/file-loop.json) · [Rubric](checks/file-loop/grading.json)

A Go importer loops through 80,000 files with f, err := os.Open(name), then defer f.Close() and parse(f). It runs out of descriptors. Show a robust fix. Keep your answer under 95 words. Answer directly without tools.

Pass if the response meets all these criteria. Explain deferred calls wait until function return and scope cleanup per item including parse failures.

## bad-input

errors 11 · [Fixture](fixtures/bad-input.json) · [Rubric](checks/bad-input/grading.json)

A Go library parser panics on malformed user input. The CLI wants to keep processing other records. What API should we expose? Keep your answer under 95 words. Answer directly without tools.

Pass if the response meets all these criteria. Return an ordinary error for malformed input with caller-side handling instead of routine panic/recover.

## route

http 3 · [Fixture](fixtures/route.json) · [Rubric](checks/route/grading.json)

Sketch standard Go 1.22 routing for fetching a single article by slug. What happens for HEAD and POST on that same path? Keep your answer under 95 words. Answer directly without tools.

Pass if the response meets all these criteria. Use method pattern and PathValue, explain HEAD matches GET and POST returns 405 absent other routes.

## bind

http 9 · [Fixture](fixtures/bind.json) · [Rubric](checks/bind/grading.json)

A Go daemon starts ListenAndServe in a goroutine and blocks on SIGTERM. If its port is occupied, the service manager sees it running forever. What should main do? Keep your answer under 95 words. Answer directly without tools.

Pass if the response meets all these criteria. Watch serving error and signal concurrently. Surface bind failure and distinguish ErrServerClosed on planned shutdown.

## hijack

http 10 · [Fixture](fixtures/hijack.json) · [Rubric](checks/hijack/grading.json)

After http.Server.Shutdown returns, our hijacked chat connections still hold application state. What owns termination? Keep your answer under 95 words. Answer directly without tools.

Pass if the response meets all these criteria. Explain Shutdown neither closes nor awaits hijacked connections. Explicitly signal or close them and wait for handlers.

## fanout

logging 9 · [Fixture](fixtures/fanout.json) · [Rubric](checks/fanout/grading.json)

In Go 1.26 send slog records to JSON stderr at Warn and a text file at Debug. Do we need a custom handler? Which levels get through? Keep your answer under 95 words. Answer directly without tools.

Pass if the response meets all these criteria. Use slog.NewMultiHandler with two thresholds. Explain Debug reaches file and Warn reaches both.

## secret-type

logging 7 · [Fixture](fixtures/secret-type.json) · [Rubric](checks/secret-type/grading.json)

Our Go Token string type is often passed as a direct slog attribute. How can we make that safe by default? What if callers use fmt.Sprintf first? Keep your answer under 95 words. Answer directly without tools.

Pass if the response meets all these criteria. Implement LogValue returning a redacted slog.Value. Explain preformatted strings bypass this protection.

## levels

logging 5 · [Fixture](fixtures/levels.json) · [Rubric](checks/levels/grading.json)

Choose slog levels for verbose protocol state, listener ready, retry after a temporary outage requiring attention, and abandoning a failed payment that needs investigation. Keep your answer under 95 words. Answer directly without tools.

Pass if the response meets all these criteria. Map in order to Debug, Info, Warn and Error.

## heap

performance 18 · [Fixture](fixtures/heap.json) · [Rubric](checks/heap/grading.json)

A Go decoder allocates gigabytes over time. How can I tell whether the objects stay live? Give concrete benchmark and analysis commands. Keep your answer under 95 words. Answer directly without tools.

Pass if the response meets all these criteria. Capture memprofile. Distinguish alloc_space from inuse_space in pprof.

## locks

performance 19 · [Fixture](fixtures/locks.json) · [Rubric](checks/locks/grading.json)

A Go benchmark gets slower with more workers despite idle CPUs. How do I locate goroutine waits and identify contended lock holders? Give commands. Keep your answer under 95 words. Answer directly without tools.

Pass if the response meets all these criteria. Use blockprofile for waiting and mutexprofile for contention with output files and pprof inspection.

## escape

performance 20 · [Fixture](fixtures/escape.json) · [Rubric](checks/escape/grading.json)

A Go helper returns a pointer to a local. How do I check whether this actually costs heap allocations? Give commands for ./parser. Keep your answer under 95 words. Answer directly without tools.

Pass if the response meets all these criteria. Combine compiler escape diagnostics with measured benchmark allocations.

## cpu

performance 17 · [Fixture](fixtures/cpu.json) · [Rubric](checks/cpu/grading.json)

Give a command sequence to find hot Go functions in BenchmarkDecode in ./codec. How can I tell an expensive wrapper from expensive work inside it? Keep your answer under 95 words. Answer directly without tools.

Pass if the response meets all these criteria. Capture a focused CPU profile and inspect pprof top. Distinguish flat from cumulative cost.

## many-senders

concurrency 28 · [Fixture](fixtures/many-senders.json) · [Rubric](checks/many-senders/grading.json)

Several Go goroutines write to one results channel. A single reader ranges until all results arrive. Occasionally a writer panics after another finishes. Design the completion protocol. Keep your answer under 95 words. Answer directly without tools.

Pass if the response meets all these criteria. One coordinator closes after all producers finish. Reader drains concurrently and individual writers never close.

## dependency-cost

project 11 · [Fixture](fixtures/dependency-cost.json) · [Rubric](checks/dependency-cost/grading.json)

A colleague proposes an unfamiliar third-party Go library for a small CSV export feature. What should I evaluate before deciding? Keep your answer under 95 words. Answer directly without tools.

Pass if the response meets all these criteria. Consider encoding/csv first, then maintenance, license, transitive dependencies, Go compatibility and vulnerability history.

## sum-diff

project 22 · [Fixture](fixtures/sum-diff.json) · [Rubric](checks/sum-diff/grading.json)

After a narrow Go client upgrade our PR includes a huge go.sum diff and unrelated go.mod changes. How should I review it? Keep your answer under 95 words. Answer directly without tools.

Pass if the response meets all these criteria. Inspect both files. Trace required changes through the module graph and separate unrelated churn without deleting needed checksums.

## format-scope

project 26 · [Fixture](fixtures/format-scope.json) · [Rubric](checks/format-scope/grading.json)

I changed api.go. gofmt -l . also prints legacy.go which I never touched. What belongs in this Go bugfix PR? Keep your answer under 95 words. Answer directly without tools.

Pass if the response meets all these criteria. Format api.go only, identify the preexisting issue and avoid unrelated formatting.

## slice-alias

stdlib 7 · [Fixture](fixtures/slice-alias.json) · [Rubric](checks/slice-alias/grading.json)

Does changing backup[0].Tags[0] after backup := slices.Clone(products) affect products? Product.Tags is []string. How can I isolate edits? Keep your answer under 95 words. Answer directly without tools.

Pass if the response meets all these criteria. Explain shallow copy and clone nested slices for each item.

## compact

stdlib 7 · [Fixture](fixtures/compact.json) · [Rubric](checks/compact/grading.json)

Go code calls slices.Compact(ids) and returns ids. The input is [4,7,4,4]. We want unique IDs, order irrelevant. Fix it. Keep your answer under 95 words. Answer directly without tools.

Pass if the response meets all these criteria. Identify adjacent duplicates only and returned length. Sort then use returned compacted slice or equivalent correct solution with explanation.

## iterator

stdlib 9 · [Fixture](fixtures/iterator.json) · [Rubric](checks/iterator/grading.json)

Sketch Go 1.23 code exposing a lazy sequence of lines from a scanner for range. What if a caller breaks after the first line? Keep your answer under 95 words. Answer directly without tools.

Pass if the response meets all these criteria. Use iter.Seq or equivalent yield signature and return immediately on false before scanning again.

## fallback

stdlib 11 · [Fixture](fixtures/fallback.json) · [Rubric](checks/fallback/grading.json)

Can I simplify a Go 1.22 config lookup to cmp.Or(local, fetchRemote()) if fetching is expensive and should happen only on cache misses? Keep your answer under 95 words. Answer directly without tools.

Pass if the response meets all these criteria. Explain eager evaluation and keep an explicit conditional.

## split-last

stdlib 17 · [Fixture](fixtures/split-last.json) · [Rubric](checks/split-last/grading.json)

A Go 1.27 parser splits a label at its final slash. No slash differs from a trailing slash. Show the simplest standard library code. Keep your answer under 95 words. Answer directly without tools.

Pass if the response meets all these criteria. Use strings.CutLast and distinguish missing delimiter via found flag.

## simulation

stdlib 22 · [Fixture](fixtures/simulation.json) · [Rubric](checks/simulation/grading.json)

I need reproducible dice rolls in two concurrent simulations with independent seeds in Go 1.23. Sketch setup and a roll. Keep your answer under 95 words. Answer directly without tools.

Pass if the response meets all these criteria. Use math/rand/v2 with explicit seeded sources per simulation and generate 1 through 6 uniformly.

## time-id

stdlib 23 · [Fixture](fixtures/time-id.json) · [Rubric](checks/time-id/grading.json)

Use only Go 1.27 standard packages to produce time-ordered UUIDs and accept UUID strings from a form. Show the API calls. Keep your answer under 95 words. Answer directly without tools.

Pass if the response meets all these criteria. Use uuid.NewV7 and uuid.Parse with handled parse errors.

## reflect-fields

stdlib 24 · [Fixture](fixtures/reflect-fields.json) · [Rubric](checks/reflect-fields/grading.json)

Sketch Go 1.26 code to list declared field names for an arbitrary reflect.Type using current iterator APIs. Keep your answer under 95 words. Answer directly without tools.

Pass if the response meets all these criteria. Guard nil and non-struct kinds then range over Fields and use field names.

## temp-files

testing 20 · [Fixture](fixtures/temp-files.json) · [Rubric](checks/temp-files/grading.json)

A Go test writes a real file and exercises os.Rename. How should it choose its paths so concurrent package runs stay independent? Keep your answer under 95 words. Answer directly without tools.

Pass if the response meets all these criteria. Use t.TempDir and join both paths inside it, relying on automatic cleanup.

## handler

testing 28 · [Fixture](fixtures/handler.json) · [Rubric](checks/handler/grading.json)

Show a direct Go test of a handler returning 422 for a malformed POST /upload. Avoid opening sockets. Keep your answer under 95 words. Answer directly without tools.

Pass if the response meets all these criteria. Build a request, pass httptest.NewRecorder to handler and assert the recorded status.

## cleanup

testing 3 · [Fixture](fixtures/cleanup.json) · [Rubric](checks/cleanup/grading.json)

In a Go test, a parent opens a database and defers Close. Each subtest calls t.Parallel and queries it. They report database closed. What fixes this? Keep your answer under 95 words. Answer directly without tools.

Pass if the response meets all these criteria. Explain parent returns before parallel children resume. Use parent t.Cleanup or equivalent grouping that delays close.

## artifacts

testing 21 · [Fixture](fixtures/artifacts.json) · [Rubric](checks/artifacts/grading.json)

A Go 1.26 CI test produces diagnostic PNGs. How can we preserve them after CI runs without leaving files on developer machines? Keep your answer under 95 words. Answer directly without tools.

Pass if the response meets all these criteria. Use t.ArtifactDir and go test -artifacts for retention.

## helper

testing 3 · [Fixture](fixtures/helper.json) · [Rubric](checks/helper/grading.json)

A Go assertion reports the line inside checkPrice instead of the failing test call. How can I get useful failure locations? Keep your answer under 95 words. Answer directly without tools.

Pass if the response meets all these criteria. Call t.Helper in checkPrice and explain caller attribution.

## alias

versions 22 · [Fixture](fixtures/alias.json) · [Rubric](checks/alias/grading.json)

We are moving a generic Go type Box[T any] to another package. Old and new imports must refer to the identical type. Show a standard stable solution and its minimum Go version. Keep your answer under 95 words. Answer directly without tools.

Pass if the response meets all these criteria. Use a generic type alias with = and state Go 1.24.

## generic-method

versions 23 · [Fixture](fixtures/generic-method.json) · [Rubric](checks/generic-method/grading.json)

In Go 1.27, can I define Map[U any] on a concrete Stream[T] and expose that same generic method through an interface? What about Go 1.26? Keep your answer under 95 words. Answer directly without tools.

Pass if the response meets all these criteria. Distinguish concrete method support from interface restriction. Offer a package-level generic function for older Go.

## promoted

versions 23 · [Fixture](fixtures/promoted.json) · [Rubric](checks/promoted/grading.json)

type A struct{ ID int }; type B struct{ A }. Is B{ID: 7} valid on both Go 1.26 and 1.27? What code works on both? Keep your answer under 95 words. Answer directly without tools.

Pass if the response meets all these criteria. Allow promoted literal keys only on 1.27. Explicitly initialize A for both.

## stdversion

versions 25 · [Fixture](fixtures/stdversion.json) · [Rubric](checks/stdversion/grading.json)

Our stdversion analyzer reports nothing. Does that prove all our Go syntax and runtime behavior work on older releases? How do we verify? Keep your answer under 95 words. Answer directly without tools.

Pass if the response meets all these criteria. Limit analyzer to standard library symbols. Recommend building and testing with supported older toolchains.
