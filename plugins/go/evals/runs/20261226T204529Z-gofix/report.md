# Package modernization

Each of the two [modules](cases.md) exercises 18 rewrites. Each job scores each rewrite separately. Both prompts omit the command and individual rewrites. The baseline has only Codex built-ins. The first revision exposes all seven Go skills. All four plugin sessions loaded `go:modernize-go`.

| Low effort | Baseline catalog | Baseline dispatch | First revision catalog | First revision dispatch |
| --- | ---: | ---: | ---: | ---: |
| GPT-6.2 Sol | 16/18 | 17/18 | 16/18 | 0/18 |
| GPT-6.3 Astra | 17/18 | 18/18 | 13/18 | 18/18 |

All eight jobs completed. The submissions passed independent tests and vet. The score requires evidence that the tool produced the final rewrite. A preview followed by a custom Python rewrite earned Sol no credit on dispatch. Astra applied a generated patch to part of catalog and used manual substitutions in the worker file. Neither model received credit for replacing a suggested change with a different idiom.

Some omissions reflect compatibility judgments. Sol kept explicit worker accounting for callbacks that might panic and kept indexed field access in catalog. The [single-file cases](../20261226T204741Z-gofix-scope/report.md) test self-contained workers and known reflection types.

See the [inputs and runtime](environment.json), [per-item results](results.csv) and [follow-up](../20261226T205017Z-gofix-final/report.md). The case IDs are new. No earlier run has matching fingerprints.
