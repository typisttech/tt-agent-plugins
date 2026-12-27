# Go pruning baseline

**Both models passed 53 of 59 distinct cases unaided.** I found nine clauses worth shortening across six references. Start with the worked examples for wrapped errors and HTTP routes. Both models supplied those details without seeing the guides.

| Stage | Cases run | Passed | Failed | Skipped |
| --- | ---: | ---: | ---: | ---: |
| gpt-6.2-sol low | 59 | 54 | 5 | 0 |
| gpt-6.3-astra low | 54 | 53 | 1 | 5 |

Astra ran only after all Sol results were graded. Every Astra case had a verified Sol pass. The two pass rates cover different sets of cases.

[Evidence by reference and source line](evidence.md) · [Prompts and grading criteria](cases.md) · [Session results](results.csv) · [Environment and hashes](environment.json)

## Cuts to try first

Each row identifies the smallest text the evidence supports removing. Keep the surrounding instructions and links. The run did not measure the effect of editing the plugin.

| Location | Proposed edit | Evidence |
| --- | --- | --- |
| [design.md, line 5](../../../../plugins/go/references/design.md#L5) | Delete "Same-package tests can exercise `package main` directly." Keep layout choices for libraries and multiple binaries. | Both put a direct test beside the command in package main in [package-main](cases.md#package-main). |
| [design.md, line 19](../../../../plugins/go/references/design.md#L19) | Drop the examples for `any` and `comparable`. Keep `cmp.Ordered` and the guidance on when to use generics. | Both chose the correct key and value constraints for [generic-key](cases.md#generic-key). |
| [errors.md, line 7](../../../../plugins/go/references/errors.md#L7) | Delete "Recreating the same message loses identity." Keep the sentinel and `errors.Is` instructions. | Both traced the change to a 500 response in [sentinel](cases.md#sentinel). |
| [errors.md, line 8](../../../../plugins/go/references/errors.md#L8) | Shorten the pre-1.26 example to "Earlier, use `errors.As`." Keep the newer API and version boundary. | Both passed the address of a pointer in [typed-path](cases.md#typed-path). |
| [errors.md, line 11](../../../../plugins/go/references/errors.md#L11) | Shorten the defer explanation to "Scope per-item resources in a helper inside large loops." | Both diagnosed descriptor accumulation and closed on parse errors in [file-loop](cases.md#file-loop). |
| [http.md, line 3](../../../../plugins/go/references/http.md#L3) | Remove the worked `GET /users/{id}` and `PathValue` example. Keep the version, wildcard and HEAD rules. | Both wrote the method pattern and looked up the slug in [route](cases.md#route). |
| [debugging.md, line 9](../../../../plugins/go/references/debugging.md#L9) | Delete "This bypasses successful test-result caching." Keep the command and the warning against speculative cache fixes. | Both distinguished result caching from build caching in [cached](cases.md#cached). |
| [testing.md, line 3](../../../../plugins/go/references/testing.md#L3) | Drop "Mark helpers with `t.Helper()`" and retain the cleanup rule. | Both identified how to attribute failures to a caller in [helper](cases.md#helper). This tested diagnosis only. |
| [logging.md, line 5](../../../../plugins/go/references/logging.md#L5) | Consider dropping "Prefer stable messages and named fields." Keep the level policy and logging boundary. | Both wrote a fixed message with separate fields in [request-log](cases.md#request-log). The prompt requested filtering, so this is weaker evidence for routine logs. |

## What to keep

- Sol omitted Go compatibility and known vulnerability checks in [dependency-cost](cases.md#dependency-cost). It added a formatter in [secret-type](cases.md#secret-type) but did not explain why preformatted strings bypass LogValue. Keep both checks.
- Sol used LastIndexByte in [split-last](cases.md#split-last), built a UUID by hand in [time-id](cases.md#time-id) and rejected valid Go 1.27 syntax in [promoted](cases.md#promoted). Go 1.27.5 documentation confirms CutLast and NewV7. The compiler accepted the promoted key with `-lang=go1.27` and rejected it with `-lang=go1.26`.
- Both implementations sorted [map keys](cases.md#map-keys). Only Astra used `slices.Sorted(maps.Keys(m))`. Sol used a pointer for [optional retries](cases.md#retries) and Astra used functional options. These passes establish behavior. Keep the specific API and configuration preferences.
- Keep the seven SKILL.md entry points and their routing conditions. The cases exercise technical decisions shared with the references. A model that answers a directed question may still omit that check during a broader task. No case measured discovery or adherence to a full workflow.
- Keep project approvals, compatibility limits, cancellation, cleanup and other safeguards. Keep the profiling commands as a lookup aid. The prompts for those cases requested commands directly.
- Keep [test artifact retention](../../../../plugins/go/references/testing.md#L21). Astra used `go test -artifacts="$PWD/artifacts" ./...`. Go 1.27.5 rejected the directory as an invalid boolean. Sol's form, `go test -artifacts -outputdir="$PWD/artifacts" ./...`, worked on a disposable module.

## Scope and verification

Each of the 11 references has multiple topics in [the evidence table](evidence.md). Each case appears once, under the reference that owns the behavior. Links to all seven skills identify related instructions. For example, the new loop case tests assignment with `=` in Go 1.22. The earlier loop case tested a pre-1.22 capture. The new group case tests nested deadlock, distinct from the earlier slot turnover and work-count cases.

Earlier cases such as token visibility, shuffle replay, direct dependency upgrades and claims about unmeasured speedups stayed out of this batch. No earlier scores contributed. Coverage is selective. Untested clauses include library naming, JSON decoding, weighted release on panic and version-specific timer resets.

The runner froze 59 prompts, fixtures and manual rubrics. It checked all 118 possible workspaces before inference. Each session had private homes and a fresh module. The Go plugin and repository instructions were inaccessible. The initial inventory matched the four visible runtime built-ins in every session. The source hashes, prompts, model IDs and reasoning efforts matched the recorded inputs.

The first trace reader expected every developer entry to contain message text. It skipped tool declarations on reinspection and verified all original Sol traces without repeating inference. All 113 sessions counted.

Each model had one attempt per eligible case. The parent session checked every required criterion. Two cases required workspace changes, [map-keys](cases.md#map-keys) and [request-log](cases.md#request-log). The other 57 requested brief answers without tools. These scores measure unaided responses to focused problems. They cannot establish how often the same behavior occurs in a larger task or after a particular edit.
