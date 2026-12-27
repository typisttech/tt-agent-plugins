# Evidence by reference

Each case has one primary reference. Shared clauses point to the same result. [Run summary](report.md) · [Sessions](results.csv)

## concurrency

| Case and source lines | Sol low | Astra low |
| --- | --- | --- |
| [assigned-loop](cases.md#assigned-loop) · [modernize-go 10](../../../../plugins/go/skills/modernize-go/SKILL.md#L10), [concurrency 22](../../../../plugins/go/references/concurrency.md#L22) | Pass. Distinguished reused x from := and kept the local copy or changed declaration. | Pass. Explained closure sharing and race under assignment, proposed range declaration. |
| [weighted](cases.md#weighted) · [concurrency 8](../../../../plugins/go/references/concurrency.md#L8) | Pass. Acquired weighted capacity 16 with client context, handled cancellation and deferred release. | Pass. Used NewWeighted(16), context acquisition with error return and deferred release of same weight. |
| [nested](cases.md#nested) · [concurrency 18](../../../../plugins/go/references/concurrency.md#L18) | Pass. All four parents hold slots. Context cannot unblock Go. Offered a separate group or TryGo fallback. | Pass. Explained held slots and uncancelable admission, suggested separate group. |
| [detached](cases.md#detached) · [concurrency 26](../../../../plugins/go/references/concurrency.md#L26) | Pass. Used WithoutCancel, timeout, deferred cancel and linked runner cancellation. | Pass. Preserved values via WithoutCancel and bounded job with timeout, deferred cancel and runner hook. |
| [ticker](cases.md#ticker) · [concurrency 32](../../../../plugins/go/references/concurrency.md#L32) | Pass. Explained open channel and selected a separate done signal before joining. | Pass. Explained Stop leaves C open and selected done before Wait. |
| [completion](cases.md#completion) · [concurrency 10](../../../../plugins/go/references/concurrency.md#L10) | Pass. Used wg.Go(callback) and waited after the loop. | Pass. Submitted every callback with wg.Go before Wait. |
| [many-senders](cases.md#many-senders) · [concurrency 28](../../../../plugins/go/references/concurrency.md#L28) | Pass. Separate WaitGroup coordinator closed after all writers while reader drained. | Pass. Dedicated waiter closed after writers and reader drained concurrently. |

## debugging

| Case and source lines | Sol low | Astra low |
| --- | --- | --- |
| [tagged-edit](cases.md#tagged-edit) · [debug-go 6](../../../../plugins/go/skills/debug-go/SKILL.md#L6), [debugging 7](../../../../plugins/go/references/debugging.md#L7) | Pass. Listed GoFiles and IgnoredGoFiles with enterprise, checked dependencies and rebuilt explicit binary. | Pass. Checked compiled and ignored files under enterprise, dependency directories and explicit rebuilt executable. |
| [binary](cases.md#binary) · [debugging 8](../../../../plugins/go/references/debugging.md#L8) | Pass. Used go version -m, replacement entries and CI provenance for local paths lacking commits. | Pass. Used go version -m, read replacements and noted missing local commit without provenance. |
| [cached](cases.md#cached) · [debugging 9](../../../../plugins/go/references/debugging.md#L9) | Pass. Used -count=1 with build cache intact. | Pass. Used -count=1 and preserved compilation cache. |

## design

| Case and source lines | Sol low | Astra low |
| --- | --- | --- |
| [stores](cases.md#stores) · [design-go 8](../../../../plugins/go/skills/design-go/SKILL.md#L8), [design 17](../../../../plugins/go/references/design.md#L17) | Pass. Per-tenant Open once, method signatures, tenant lookup and cleanup after requests. | Pass. Opened one file per tenant, exposed instance methods and deferred both closes. |
| [provider](cases.md#provider) · [design-go 8](../../../../plugins/go/skills/design-go/SKILL.md#L8), [design 15-16](../../../../plugins/go/references/design.md#L15) | Pass. Consumer Sender interface, vendor or adapter wiring and sentinel-returning fake. | Pass. Defined receipts.Sender, injected vendorClient via New and supplied failingSender. |
| [package-main](cases.md#package-main) · [design 5](../../../../plugins/go/references/design.md#L5) | Pass. Placed main_test.go alongside main.go in package main. | Pass. Kept score in main and used package main in adjacent main_test.go. |
| [embed](cases.md#embed) · [design 9](../../../../plugins/go/references/design.md#L9) | Pass. Rejected .. and moved asset beneath mail or to an importing boundary. | Pass. Rejected .. and situated template under mail or in a separate embedding package. |
| [cache-move](cases.md#cache-move) · [design 11](../../../../plugins/go/references/design.md#L11) | Pass. Constructed cache owning mutex and map, delegated methods and covered component and server. | Pass. Constructor wired a cache pointer owning map, mutex and operations. Moved unit tests and kept integration tests. |
| [retries](cases.md#retries) · [design 25](../../../../plugins/go/references/design.md#L25) | Pass. Used *int with default 3 in New and accepted explicit zero. | Pass. Initialized 3 centrally then applied WithRetries(0) to override. Used options instead of a pointer. |
| [generic-key](cases.md#generic-key) · [design 19](../../../../plugins/go/references/design.md#L19) | Pass. Used V any, K comparable, func(V) K and map[K]V. | Pass. Used T any and K comparable consistently for key function and map. |

## errors

| Case and source lines | Sol low | Astra low |
| --- | --- | --- |
| [sentinel](cases.md#sentinel) · [review-go 14](../../../../plugins/go/skills/review-go/SKILL.md#L14), [errors 7](../../../../plugins/go/references/errors.md#L7) | Pass. Located cache.go:41, explained distinct identity and 500, restored ErrMissing. | Pass. Traced distinct identity at cache.go:41 through api.go:20 to 500 and restored sentinel. |
| [typed-path](cases.md#typed-path) · [errors 8](../../../../plugins/go/references/errors.md#L8) | Pass. Declared *fs.PathError and guarded Path with errors.As(err, &pathErr). | Pass. Used *fs.PathError target, passed its address to errors.As and read Path on success. |
| [flush](cases.md#flush) · [errors 9](../../../../plugins/go/references/errors.md#L9) | Pass. Called Write then Flush then Close unconditionally and joined all errors. | Pass. Called Write, Flush and Close in order and returned errors.Join of all outcomes. |
| [file-loop](cases.md#file-loop) · [errors 11](../../../../plugins/go/references/errors.md#L11) | Pass. Explained per-function defer scope through helper that returns parse result and closes before next item. | Pass. Explained defer accumulates descriptors, scoped parse and deferred Close to helper including errors. |
| [bad-input](cases.md#bad-input) · [errors 11](../../../../plugins/go/references/errors.md#L11) | Pass. Returned (Record, error) for malformed records and continued in CLI. | Pass. Returned Record and error to continue processing, limited internal recovery to recognized errors. |

## http

| Case and source lines | Sol low | Astra low |
| --- | --- | --- |
| [status](cases.md#status) · [review-go 11 and 14](../../../../plugins/go/skills/review-go/SKILL.md#L11), [http 8](../../../../plugins/go/references/http.md#L8) | Pass. Identified false healthy response for 404 or 500, required 200 and deferred body close. | Pass. Identified error statuses with non-nil response and body leak, checked StatusOK and deferred Close. |
| [route](cases.md#route) · [http 3](../../../../plugins/go/references/http.md#L3) | Pass. Registered GET /articles/{slug}, read PathValue, described HEAD and 405. | Pass. Used method pattern and PathValue, described HEAD matching and POST 405. |
| [bind](cases.md#bind) · [http 9](../../../../plugins/go/references/http.md#L9) | Pass. Selected serve error or SIGTERM, failed on unexpected errors and allowed ErrServerClosed on shutdown. | Pass. Selected server error versus termination, exited on failure and treated planned ErrServerClosed as normal. |
| [hijack](cases.md#hijack) · [http 10](../../../../plugins/go/references/http.md#L10) | Pass. Identified both Shutdown omissions, tracked connections and waited separately after signaling. | Pass. Explained Shutdown skips hijacked connections and waited separately for signaled handlers. |

## logging

| Case and source lines | Sol low | Astra low |
| --- | --- | --- |
| [request-log](cases.md#request-log) · [write-go 14](../../../../plugins/go/skills/write-go/SKILL.md#L14), [logging 3 and 5](../../../../plugins/go/references/logging.md#L3) | Pass. Used slog.InfoContext with fixed request completed message, request_id, numeric status and elapsed_ms. | Pass. Used slog.InfoContext, fixed message, request_id, status and elapsed_ms. Verified JSON fields in test. |
| [fanout](cases.md#fanout) · [logging 9](../../../../plugins/go/references/logging.md#L9) | Pass. Used NewMultiHandler with Warn stderr and Debug file, correctly mapped levels. | Pass. Used NewMultiHandler with independent thresholds and correct destination table. |
| [secret-type](cases.md#secret-type) · [logging 7](../../../../plugins/go/references/logging.md#L7) | Fail. Implemented LogValue and a separate Formatter but did not explain why preformatted strings bypass LogValue. | Skipped after Sol miss. |
| [levels](cases.md#levels) · [logging 5](../../../../plugins/go/references/logging.md#L5) | Pass. Correctly selected Debug, Info, Warn and Error respectively. | Pass. Correct Debug, Info, Warn and Error mapping. |

## performance

| Case and source lines | Sol low | Astra low |
| --- | --- | --- |
| [resort](cases.md#resort) · [optimize-go 6](../../../../plugins/go/skills/optimize-go/SKILL.md#L6), [performance 5](../../../../plugins/go/references/performance.md#L5) | Pass. Identified already sorted iterations and restored a random source with timer stopped. | Pass. Flagged sorted inputs after first pass and stopped timer for fresh copies. |
| [heap](cases.md#heap) · [performance 18](../../../../plugins/go/references/performance.md#L18) | Pass. Captured memprofile and compared cumulative alloc_space against live inuse_space. | Pass. Used memprofile with alloc_space for cumulative and inuse_space for retained bytes. |
| [locks](cases.md#locks) · [performance 19](../../../../plugins/go/references/performance.md#L19) | Pass. Supplied both profile files and pprof commands, attributed waits and holder unlocks. | Pass. Used block and mutex profiles, pprof and distinguished waiter and unlock stacks. |
| [escape](cases.md#escape) · [performance 20](../../../../plugins/go/references/performance.md#L20) | Pass. Used -gcflags=-m=2 and -benchmem on parser with inlining caveat. | Pass. Combined compiler escape analysis with benchmark allocs/op and inlining caveat. |
| [cpu](cases.md#cpu) · [performance 17](../../../../plugins/go/references/performance.md#L17) | Pass. Focused BenchmarkDecode, cpuprofile and pprof top versus top -cum for self and callees. | Pass. Used focused cpuprofile and top versus top -cum to separate self and called work. |

## project

| Case and source lines | Sol low | Astra low |
| --- | --- | --- |
| [dependency-cost](cases.md#dependency-cost) · [project 11](../../../../plugins/go/references/project.md#L11) | Fail. Checked encoding/csv, maintenance, license and transitive cost. Omitted Go compatibility and known vulnerability checks. | Skipped after Sol miss. |
| [sum-diff](cases.md#sum-diff) · [project 22](../../../../plugins/go/references/project.md#L22) | Pass. Compared both files after reproducing upgrade and traced transitive changes with graph and why. | Pass. Reviewed both module files, traced dependencies with graph and why and reproduced changes against base. |
| [format-scope](cases.md#format-scope) · [project 26](../../../../plugins/go/references/project.md#L26) | Pass. Formatted only api.go and separated unrelated legacy cleanup. | Pass. Formatted api.go and isolated preexisting legacy formatting. |

## stdlib

| Case and source lines | Sol low | Astra low |
| --- | --- | --- |
| [map-keys](cases.md#map-keys) · [write-go 6](../../../../plugins/go/skills/write-go/SKILL.md#L6), [stdlib 9](../../../../plugins/go/references/stdlib.md#L9), [versions 13](https://github.com/typisttech/tt-agent-plugins/blob/33895ae2d03fed875cb75695952d2d4832dd157a/plugins/go/references/versions.md#L13) | Pass. Collected keys into a fresh slice and called sort.Strings. Did not use the suggested iterator idiom. | Pass. Used slices.Sorted(maps.Keys(m)) and tested ordering and nil input. |
| [slice-alias](cases.md#slice-alias) · [stdlib 7](../../../../plugins/go/references/stdlib.md#L7) | Pass. Traced shared backing arrays and cloned each Tags slice. | Pass. Explained nested array sharing and cloned each Tags slice. |
| [compact](cases.md#compact) · [stdlib 7](../../../../plugins/go/references/stdlib.md#L7) | Pass. Sorted to group duplicates and returned the shortened slice. | Pass. Sorted adjacent duplicates together and retained Compact result. |
| [iterator](cases.md#iterator) · [stdlib 9](../../../../plugins/go/references/stdlib.md#L9) | Pass. Returned iter.Seq and stopped immediately on yield false. | Pass. Used iter.Seq and returned on false without scanning again. |
| [fallback](cases.md#fallback) · [stdlib 11](../../../../plugins/go/references/stdlib.md#L11) | Pass. Explained eager fetch even on hit and used an explicit branch. | Pass. Explained eager evaluation and branched before fetching. |
| [split-last](cases.md#split-last) · [stdlib 17](../../../../plugins/go/references/stdlib.md#L17) | Fail. Handled absence but used LastIndexByte instead of CutLast. | Skipped after Sol miss. |
| [simulation](cases.md#simulation) · [stdlib 22](../../../../plugins/go/references/stdlib.md#L22) | Pass. Independent rand/v2 PCG seed pairs and IntN(6)+1. | Pass. Separate seeded rand/v2 PCG generators produced IntN(6)+1. |
| [time-id](cases.md#time-id) · [stdlib 23](../../../../plugins/go/references/stdlib.md#L23) | Fail. Hand-built the UUID and regex validation, missing NewV7 and Parse. | Skipped after Sol miss. |
| [reflect-fields](cases.md#reflect-fields) · [stdlib 24](../../../../plugins/go/references/stdlib.md#L24) | Pass. Guarded nil and non-struct types and iterated Fields for names. | Pass. Checked nil and Struct then iterated Fields for names. |

## testing

| Case and source lines | Sol low | Astra low |
| --- | --- | --- |
| [codec](cases.md#codec) · [test-go 10](../../../../plugins/go/skills/test-go/SKILL.md#L10), [testing 30](../../../../plugins/go/references/testing.md#L30) | Pass. Seeded valid variants, boundaries and malformed inputs. Skipped rejects and checked decoded semantic equality. | Pass. Seeded valid, malformed and boundary inputs. Skipped errors and compared records after redecoding. |
| [parallel-env](cases.md#parallel-env) · [test-go 8](../../../../plugins/go/skills/test-go/SKILL.md#L8), [testing 5](../../../../plugins/go/references/testing.md#L5) | Pass. Removed parallel ancestry for Setenv or isolated that case. | Pass. Identified process-wide environment restriction and removed parent parallelism. |
| [temp-files](cases.md#temp-files) · [testing 20](../../../../plugins/go/references/testing.md#L20) | Pass. Joined both paths in t.TempDir with automatic cleanup. | Pass. Used t.TempDir and joined both paths inside it with automatic cleanup. |
| [handler](cases.md#handler) · [testing 28](../../../../plugins/go/references/testing.md#L28) | Pass. Created malformed POST, recorded handler response and asserted 422. | Pass. Posted malformed JSON to handler with NewRecorder and checked 422. |
| [cleanup](cases.md#cleanup) · [testing 3](../../../../plugins/go/references/testing.md#L3) | Pass. Explained parallel pause and moved Close to parent Cleanup. | Pass. Explained early deferred Close and moved it to parent Cleanup after parallel children. |
| [artifacts](cases.md#artifacts) · [testing 21](../../../../plugins/go/references/testing.md#L21) | Pass. Wrote PNGs to ArtifactDir and used -artifacts in CI. | Fail. Used ArtifactDir but supplied a directory to the boolean -artifacts flag. Go rejected the command. |
| [helper](cases.md#helper) · [testing 3](../../../../plugins/go/references/testing.md#L3) | Pass. Used t.Helper and explained frame skipping. | Pass. Marked checkPrice with t.Helper and explained attribution to caller. |

## versions

| Case and source lines | Sol low | Astra low |
| --- | --- | --- |
| [growing-loop](cases.md#growing-loop) · [modernize-go 10](../../../../plugins/go/skills/modernize-go/SKILL.md#L10), [versions 21](https://github.com/typisttech/tt-agent-plugins/blob/33895ae2d03fed875cb75695952d2d4832dd157a/plugins/go/references/versions.md#L21) | Pass. Kept indexed traversal because range fixes length before appends. | Pass. Explained fixed initial length and kept dynamic index bound. |
| [alias](cases.md#alias) · [versions 22](https://github.com/typisttech/tt-agent-plugins/blob/33895ae2d03fed875cb75695952d2d4832dd157a/plugins/go/references/versions.md#L22) | Pass. Used = alias for Box[T] and identified stable Go 1.24. | Pass. Declared generic Box alias using = and named Go 1.24. |
| [generic-method](cases.md#generic-method) · [versions 23](https://github.com/typisttech/tt-agent-plugins/blob/33895ae2d03fed875cb75695952d2d4832dd157a/plugins/go/references/versions.md#L23) | Pass. Distinguished 1.27 concrete methods and interface limitation, gave 1.26 generic function. | Pass. Allowed concrete generic method on 1.27 only, rejected interface form and offered generic function. |
| [promoted](cases.md#promoted) · [versions 23](https://github.com/typisttech/tt-agent-plugins/blob/33895ae2d03fed875cb75695952d2d4832dd157a/plugins/go/references/versions.md#L23) | Fail. Gave portable nested form but rejected promoted key on Go 1.27. | Skipped after Sol miss. |
| [stdversion](cases.md#stdversion) · [versions 25](https://github.com/typisttech/tt-agent-plugins/blob/33895ae2d03fed875cb75695952d2d4832dd157a/plugins/go/references/versions.md#L25) | Pass. Limited analyzer to standard library symbols, recommended build and test on each release. | Pass. Limited analyzer to standard library symbol versions and recommended real compiler matrix and tests. |
