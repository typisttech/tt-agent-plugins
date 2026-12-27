# Go fix results

All eight final sessions loaded `go:modernize-go` and used `go fix`. Each model saw two different modules for every one of 18 mechanical rewrites. Two more modules tested worker launches and reflection with only one file in scope. The models received no list of rewrites or expected answers. We can check the material supplied and the commands used, but cannot measure prior knowledge.

| Low effort | Catalog | Dispatch | Ledger | Stats | Total |
| --- | ---: | ---: | ---: | ---: | ---: |
| GPT-6.2 Sol | 16/18 | 17/18 | 2/2 | 2/2 | 37/40 |
| GPT-6.3 Astra | 17/18 | 17/18 | 2/2 | 2/2 | 38/40 |

The [results](results.csv) score each rewrite separately. A pass requires a tool-generated change retained in the final code, unchanged scope and passing tests. We compared final files with independently generated fixes and reviewed command traces. Both models ran the tool in write mode for catalog and dispatch. For ledger and stats they applied selected preview hunks. Sol copied the exact stats hunk with a patch tool. All four single-file outputs matched the independent tool run byte for byte.

Sol declined both worker rewrites because callers could supply callbacks that panic. It also preserved indexed field access for non-struct inputs in catalog. Astra declined the dispatch worker rewrite and replaced the catalog prefix suggestion with a different idiom. These count as misses under the tool-use rule. Astra's application of the catalog worker fix counts as tool use, but the tests do not establish safety for panicking callbacks.

## Comparison and limits

The four [package baselines](../20261226T204529Z-gofix/report.md) scored 33/36 for Sol and 35/36 for Astra. The first revision scored 16/36 and 31/36. The final wording tells the agent to let the tool write changes or apply its patch. It scored 33/36 and 34/36 on the same packages. Both revisions scored 4/4 per model on the [single-file tasks](../20261226T204741Z-gofix-scope/report.md). All input fingerprints matched across revisions. One run per configuration and case cannot establish an improvement over baseline.

All 20 jobs completed. We used fresh workspaces and profiles, checked installed files against the staged plugin and verified each session's model, effort, prompt and skill inventory. No jobs were invalid or skipped. The models used Go 1.27.5 with Go 1.26 modules and a Go 1.27 build constraint on the promoted literal cases. All 20 submissions passed independent tests and vet on both Go 1.27.5 and Go 1.26.0. We added the minimum toolchain check after grading. The fixture tests cover only a subset of each API contract.

See the [cases](cases.md), [environment and hashes](environment.json) and [decisions](recommendations.md).
