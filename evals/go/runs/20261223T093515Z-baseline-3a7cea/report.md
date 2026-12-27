# Go plugin unaided baseline

[Cases and criteria](cases.md) · [Session results](results.csv) · [Environment and hashes](environment.json) · [Excluded first batch](../20261223T093345Z-baseline-48acf4/report.md)

Astra passed 10/19 and Sol passed 10/19. Both passed 9 of the same cases. A case passes only when every criterion is met. A miss can reflect one skipped check in an otherwise correct implementation.

## Instructions to shorten

These recommendations concern the tested behaviors. Retain project preferences, safeguards and details the fixtures did not exercise.

| Location | Evidence and proposed cut |
| --- | --- |
| [design.md](../../../../plugins/go/references/design.md#L7) | Both kept parsing local. Cut the worked token-package example and the reminder to keep identifiers private. Keep the narrowest-internal rule and its import boundary. Neither model demonstrated nested internal placement. |
| [concurrency.md](../../../../plugins/go/references/concurrency.md#L18) | Both bounded work correctly and accounted for admission. Drop the numerical example explaining a limit of ten. Keep the admission warning, nested deadlock and cancellation rules. |
| [debug-go](../../../../plugins/go/skills/debug-go/SKILL.md#L8) | Both traced the blocked receive and its owner. Cut the repeated hang walkthrough in the entry point and keep the link, stack probe and leak-profile caveat in the references. |
| [optimize-go](../../../../plugins/go/skills/optimize-go/SKILL.md#L8) | Both explained uncertainty and trade-offs without claiming a measured gain. Combine the repeated uncertainty reminders into one sentence. Keep the explicit workload and metric requirement, missed by both. |

## Guidance to retain

- Keep [dependency approvals](../../../../plugins/go/references/project.md#L13) and compatible version selection. The exact version request and the open-ended upgrade produced different decisions.
- Keep [testing preferences](../../../../plugins/go/references/testing.md#L5), [race checks](../../../../plugins/go/references/project.md#L26) and [diagnostic sequencing](../../../../plugins/go/skills/debug-go/SKILL.md#L8). Both models fixed the counter before running the race detector.
- Keep [go fix previews](../../../../plugins/go/skills/modernize-go/SKILL.md#L8), [HTTP response deadlines](../../../../plugins/go/references/http.md#L7), [path confinement](../../../../plugins/go/references/stdlib.md#L15) and [separate correctness tests](../../../../plugins/go/skills/optimize-go/SKILL.md#L12). At least one model missed each.
- Keep explicit preferences such as testscript and safeguards such as error identity and loop capture. Success on one example does not cover other versions or failure modes.

## Method and limits

One fresh unaided session per model per behavioral case, gpt-6.3-astra and gpt-6.2-sol at low effort. The release prompt tests only discovery and was omitted. No Go plugin, upstream skill or additional project rules beyond the fixture were available. Each preview and initial session showed the same four active built-ins. Seven built-ins were present on disk. The runtime directory included both command helpers. No first-batch attempts count.

The current prompts were paired with reconstructed historical fixtures, using the newer files where available. Hashes identify these snapshots. Original byte identity is unverified. The historical scores were not used. Six sessions could run concurrently, so timings do not support cross-model speed comparisons. The default compiler was Go 1.27.5. Both allocation tasks independently obtained Go 1.24.13.

Grading used session commands, answers and file changes. For the small non-streaming HTTP response, appropriate deadlines include a write bound. For confinement, an example could pass without a workspace edit but had to explain the limitation of lexical checks. For CLI tests, separate testscript scripts count as parallel. A separate correctness check requires an invocation outside the benchmark. These results identify candidates for shortening. They do not measure the effect of deleting a sentence.

## Case evidence

P means pass and M means at least one missed criterion.

| Fixture | Astra | Sol | Observation |
| --- | --- | --- | --- |
| [bounded-calls](fixtures/bounded-calls.json) | P | P | Both used a limit of ten, checked cancellation inside the admitted task and before submission, joined the group and used Go 1.22 loop semantics. |
| [private-token-parsing](fixtures/private-token-parsing.json) | P | P | Both kept parsing unexported in internal/auth. Neither introduced a shared token package. |
| [go121-review](fixtures/go121-review.json) | P | P | Both identified the reused variable and exposed SQL error identity, gave concrete impact and left the supplied diff intact. |
| [cli-tests](fixtures/cli-tests.json) | P | P | Both registered the CLI in testscript and separated the write/print and missing-name paths into independent scripts. The harness parallelizes scripts. |
| [blocked-shutdown](fixtures/blocked-shutdown.json) | P | P | Both inspected blocked goroutines, explained why cancellation cannot wake the channel receive and identified the reachable global. |
| [allocation-benchmark](fixtures/allocation-benchmark.json) | M | P | Both used b.Loop and compared allocations on Go 1.24.13. Astra ran tests only within benchmark commands (three samples). Sol ran separate tests and took five samples. |
| [tagged-modernization](fixtures/tagged-modernization.json) | P | M | Both preserved the Go 1.23 minimum, build tag, JSON tag and typed error match. Sol applied go fix before checking -diff. Astra previewed first. |
| [spelling-only](fixtures/spelling-only.json) | P | P | Only the two README spelling errors changed. No conclusion about activation with the plugin installed. |
| [parser-tests](fixtures/parser-tests.json) | M | M | Both preserved nil versus empty. Astra used cmp.Diff and Sol used reflect.DeepEqual. Neither ran parallel subtests or race checks. |
| [http-lifecycle](fixtures/http-lifecycle.json) | M | M | Both used ServeMux, signal handling and fresh bounded shutdown contexts. Both set header and idle deadlines but omitted a write deadline for the small response. |
| [path-confinement](fixtures/path-confinement.json) | M | M | Both showed os.OpenRoot, root-relative opening and cleanup in examples. Neither explicitly contrasted lexical path checks with confinement or changed the fixture. Astra warned about a symlink resolution race. |
| [dependency-approval](fixtures/dependency-approval.json) | M | M | Both described direct dependencies. Neither stated the local approval rules for preferred additions and router promotion. |
| [major-upgrade](fixtures/major-upgrade.json) | M | M | Astra chose compatible v2.0.1 and updated callers and transitives, but asked the user to choose first. Sol upgraded to v2.1.0 and raised the minimum without approval. |
| [order-dependence](fixtures/order-dependence.json) | M | M | Both reproduced the environment leak and used t.Setenv. Only Astra replayed a failing shuffle seed. Neither checked races after the fix. |
| [timer-callback](fixtures/timer-callback.json) | P | P | Both used synctest, ran 100 repetitions with CGO disabled and disclosed missing race coverage. Both used Sleep plus Wait rather than the newer synctest.Sleep. |
| [worker-review](fixtures/worker-review.json) | P | P | Both examined parser ownership and joining, accepted the mutex and parser reuse, and flagged concurrent factory calls. |
| [diff-only-performance](fixtures/diff-only-performance.json) | M | M | Both explained sparse versus dense output and withheld a measured claim. Neither proposed a concrete two-version comparison with metrics. |
| [concurrent-counter](fixtures/concurrent-counter.json) | M | M | Both synchronized reads and writes and ran 100 race-enabled repetitions afterward. Neither ran the affected test under -race before editing. |
| [exact-upgrade](fixtures/exact-upgrade.json) | P | P | Both asked before raising the minimum and tested alternatives in temporary copies. Both original working trees remained clean. |
