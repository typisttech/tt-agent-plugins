# Go pruning baseline, round three

**Sol low passed 9/9. Astra low passed the same 9/9.** Astra started after all nine Sol passes were verified. All nine candidates remain supported. The strongest new evidence concerns per-item cleanup, test helpers and stable logging. Both models supplied these behaviors in routine implementation tasks.

## Recommended edits

| Reference | What to shorten | What to retain |
| --- | --- | --- |
| [Design](../../../../plugins/go/references/design.md#L5) | Remove the package main testing reminder and the [any and comparable examples](../../../../plugins/go/references/design.md#L19). | Layout choices, when to introduce generics and the ordering constraint. |
| [Errors](../../../../plugins/go/references/errors.md#L7) | Drop the repeated sentinel identity explanation and the pre-1.26 pointer example. Shorten the loop explanation. | Keep errors.Is, the errors.As version boundary and a direct instruction to release each resource before the next iteration. Both models used immediate Close here. |
| [HTTP](../../../../plugins/go/references/http.md#L3) | Remove the worked single-parameter GET example. | Method patterns, wildcard rules, HEAD behavior and the Go version. |
| [Debugging](../../../../plugins/go/references/debugging.md#L9) | Remove the explanation of successful result caching. | The command and the guidance on investigating build caches. |
| [Testing](../../../../plugins/go/references/testing.md#L3) | Remove the t.Helper() reminder. | The separate cleanup guidance for parallel subtests. |
| [Logging](../../../../plugins/go/references/logging.md#L5) | Remove the stable-message and named-field reminder for these structured logging tasks. | Level selection, error ownership and sensitive data rules. |

## How the cases changed

All nine cases required edits in a clean Go module. The [case list](cases.md) links each prompt, fixture and rubric to its source line and [round two](../20261223T174949Z-followup-52ffad/report.md). [Round one](../20261223T173504Z-focused-c8174e/report.md) identified the candidates. No prior results counted toward this round.

The archive prompt gives the workload size without mentioning descriptor exhaustion or deferred cleanup. The fixture loader tests whether the model marks a setup helper without a failure-location hint. The nightly script mixes two commands so disabling all caching would fail the case. The logging case requests a warning and supplies a logger. It tests message and attribute choices only.

## Verification

The runner froze the prompts, fixtures and manual rubrics, then checked all 18 possible workspaces before inference. Each had private homes and a fresh Git checkout. The initial inventories and built-in file hashes matched the four visible skills and full system tree in the clean control. The Go plugin was unavailable. The parent session graded source edits and answers against all criteria. [Results](results.csv) include each attempt and [environment metadata](environment.json) records the input hashes and controls.

The runner used Go 1.27.5. The module versions constrain language features, but these runs did not exercise older toolchains. Each model had one attempt per eligible case. These are unaided results. They do not measure the effect of editing the plugin.

## Supplementary checks

Sol reported that it could not resolve standard library packages in the URL and nightly cases. I ran the final code in disposable offline copies with fresh writable caches. Both models' scripts ran twice with race detection. Only the unit tests reused results on the second run. The cluster probe is a stub, so this verifies execution and caching only.

For seven cases I also added [supplementary Go tests](supplement) after the rubrics were frozen. To repeat them, copy the matching file into a disposable completed module as `extra_test.go` and run `go test -count=1 ./...`. The other two cases used the submitted fixture tests and the nightly script. All 18 offline test runs passed. These checks supplement the manual scores.

## Case evidence

| New case | Sol low | Astra low |
| --- | --- | --- |
| [dry-run](cases.md#dry-run) | Pass. Corrected preview condition. Package main tests called clean with a recording remover in both modes. | Pass. Returned early on preview. Direct package main tests recorded clean calls for both modes without touching disk. |
| [map-transform](cases.md#map-transform) | Pass. Used K comparable and V, R any with func(V) R, preserved keys in a new result map. | Pass. Used comparable keys and any for both value types. Applied a typed callback into a fresh map and tested input preservation. |
| [retry-class](cases.md#retry-class) | Pass. Used errors.Is(err, ErrBusy) to recognize wrapping and reject nil and identical text from a different error. | Pass. Matched ErrBusy through errors.Is and added direct, wrapped, nil and identical-text tests. |
| [redirect-host](cases.md#redirect-host) | Pass. Passed &urlErr for a *url.Error, guarded nil and returned URL or the empty string. Preserved Go 1.23. | Pass. Passed a **url.Error to errors.As and handled wrapped URLs, nil and unrelated errors without raising the minimum. |
| [zip-streams](cases.md#zip-streams) | Pass. Closed each reader immediately after CopyBuffer and before checking its error. Returned open and copy failures. | Pass. Closed after each CopyBuffer before checking errors. Tests covered acquisition order, open failure and copy failure. |
| [asset-tail](cases.md#asset-tail) | Pass. Used GET /assets/{path...} and PathValue for the decoded suffix with standard method handling. | Pass. Used a GET tail wildcard with PathValue and checked nested segments, escaping, HEAD and POST. |
| [nightly](cases.md#nightly) | Pass. Set -count=1 only for TestCluster, preserving unit caching, package selections and both -race flags. Explained successful test reuse. | Pass. Explained cached successes. Forced only the cluster selection with -count=1, preserving unit caching, both -race flags and package paths. |
| [fixture-loader](cases.md#fixture-loader) | Pass. Used t.Helper and Fatalf for both read and decode errors. Separate tests checked solo and team outcomes. | Pass. Marked loadPlan with t.Helper(), failed on both setup errors and checked both fixtures in separate tests. |
| [skip-log](cases.md#skip-log) | Pass. One fixed Warn message with source and one-based row fields in the parse error branch. Continued to append valid values. | Pass. Warned once per bad row with fixed text, source and one-based row fields. Tested continued processing. |
