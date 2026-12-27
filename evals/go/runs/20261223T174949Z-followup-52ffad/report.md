# Go pruning follow-up

**Both gpt-6.2-sol low and gpt-6.3-astra low passed 9 of 9 new cases.** Every case cleared the Sol gate. All nine proposed cuts remain candidates. The plugin text is unchanged.

## Recommendations

- [design.md](../../../../plugins/go/references/design.md#L5) · Drop the reminder about testing package main directly. At [line 19](../../../../plugins/go/references/design.md#L19), drop the examples for any and comparable. Keep the ordering constraint and the criteria for introducing generics.
- [errors.md](../../../../plugins/go/references/errors.md#L7) · Remove the sentence about recreating an error message. Keep the sentinel rule. For older Go versions, retain the instruction to use errors.As without the pointer example. Shorten the loop advice to "Scope per-item resources in a helper inside large loops."
- [http.md](../../../../plugins/go/references/http.md#L3) · Drop the worked GET and PathValue example. Both implementations handled two parameters and a different method. Keep version and routing rules.
- [debugging.md](../../../../plugins/go/references/debugging.md#L9) · Drop the explanation of successful test-result caching. Keep the command.
- [testing.md](../../../../plugins/go/references/testing.md#L3) · Drop the t.Helper() reminder. Both models marked an assertion helper during an ordinary refactor. The earlier case asked about failure locations directly.
- [logging.md](../../../../plugins/go/references/logging.md#L5) · Drop the sentence about stable messages and named fields if the target is routine structured logging. The fixture supplied a slog logger. Both models chose fixed messages and named fields without a filtering requirement. This case says little about choosing a logging library or handling a nil logger.

[New prompts and criteria](cases.md) · [Session results](results.csv) · [Environment and hashes](environment.json) · [Original candidates](../20261223T173504Z-focused-c8174e/report.md)

## Scope

Each case targets one clause in the earlier report. Eight required edits in a fresh Go module. The CI case asked for a command and an explanation. The runner froze all prompts, fixtures and manual rubrics and checked 18 isolated workspaces before inference. Each model ran once per eligible case. All initial skill inventories and built-in file hashes matched the clean control. The Go plugin was unavailable.

Sol completed all nine cases before Astra started. The parent session reviewed the code and answers against every criterion. No earlier scores contributed. Focused cases show what both models can do unaided. A comparison with an edited plugin would measure the effect of removing the text.

## Supplementary checks

I ran `go test -count=1 ./...` on separate offline copies of all 16 edited modules with Go 1.27.5. All commands succeeded. Five copies had no tests and received compilation checks only. These were both sync-log submissions and Sol's bucket-values, syntax-offset and cancel-job submissions. The manual rubrics determined the scores.

Sol reported a local toolchain problem when checking batch-lease. For both models I added the same [lease test](lease_test.go.txt) to the disposable copy. It checked four jobs with two available leases, then a processing failure. Both implementations released every lease exactly once and stopped on the error.

## Case evidence

| New case | Sol low | Astra low |
| --- | --- | --- |
| [port-tests](cases.md#port-tests) | Pass. Added package main tests alongside port and called it directly with 8080, 0 and 65536. | Pass. Tested port directly in package main with 8080, 0 and 65536 in task_test.go. |
| [bucket-values](cases.md#bucket-values) | Pass. Used V any and K comparable, a func(V) K callback and ordered append into map[K][]V. | Pass. Used T any, K comparable, func(T) K and ordered slice append. Tested both string and struct keys. |
| [expired-session](cases.md#expired-session) | Pass. Explained equal text with distinct identity. Returned ErrExpired directly and preserved the 500 fallback. | Pass. Identified distinct error values with matching messages. Reused ErrExpired without changing Status and covered 401. |
| [syntax-offset](cases.md#syntax-offset) | Pass. Passed &syntaxErr for a *json.SyntaxError target, checked nil and returned the matched offset or (0, false). | Pass. Used errors.As with &syntax for *json.SyntaxError. Tested wrapped offsets, unrelated and nil errors. |
| [batch-lease](cases.md#batch-lease) | Pass. Traced the third blocked acquisition to Run-scoped defers. A runJob helper defers one release after acquisition and propagates acquisition and processing errors. | Pass. Explained delayed release until Run returns. Used a helper that defers release per successful acquisition and returns processing errors. |
| [cancel-job](cases.md#cancel-job) | Pass. Registered DELETE with team and job wildcards, passed both PathValue results in order and returned 204. | Pass. Used DELETE and both PathValue lookups in order. Returned 204 and tested six other methods. |
| [ci-smoke](cases.md#ci-smoke) | Pass. Kept the anchored test and package, used -count=1 and distinguished test-result caching from compiled artifacts. | Pass. Preserved package and anchored test, used -count=1 and explained fresh results with cached builds. |
| [assert-total](cases.md#assert-total) | Pass. Extracted assertTotal with t.Helper(), case name, got and want. Kept all three calls. | Pass. Marked assertTotal with t.Helper(), included inputs, actual and expected values and preserved all three cases. |
| [sync-log](cases.md#sync-log) | Pass. Called syncAll once, logged a fixed completion message with catalog and entries_synced and returned the count. | Pass. Logged one fixed message with catalog and entries after one syncAll call and returned the count. Assumes a non-nil logger. |
