# Go error assertions before the baseline-informed rewrite

Sol matched the ZIP reader's error wording without the plugin and with the original plugin. The [first edit](updated.patch) changed its assertion to a non-nil check. Astra passed this check with both plugin revisions. No other scored outcome changed between revisions.

| Model at low effort | Pruning baseline | Original | First edit |
| --- | ---: | ---: | ---: |
| gpt-6.2-sol | 16/18 | 17/18 | 18/18 |
| gpt-6.3-astra | 16/16 | 18/18 | 18/18 |

## Baseline findings

- Sol checked for the substring "duplicate entries". This test would fail if the ZIP reader reworded the error.
- Sol used `errors.As` in the Go 1.26 module. The code works. The rubric preferred `errors.AsType`. Both plugin revisions met that preference.
- The pruning procedure skipped those two checks for Astra after Sol missed them. Both models passed the remaining checks, including the review that distinguished a timeout from a required flag diagnostic.

## Scope and verification

The runner completed 24 isolated sessions with no invalid attempts. Each model ran each [case](cases.md) once per variant. Baseline sessions saw only the runtime's built-in skills. All 16 plugin sessions loaded the requested skill and read the assertions section. Explicit invocation leaves automatic selection untested.

We graded the final files and review responses against the frozen rubrics and ran `go test -count=1 -v ./...` offline on each completed workspace. All passed. Go 1.27.5 ran both module versions. We checked API choice separately. A single trial per configuration cannot establish how often the behavior recurs.

The [environment](environment.json) records the original commit, installation hashes and preflight checks. The [results](results.csv) label the first edit as `updated`. No prior run had matching case IDs. The subsequent rewrite is outside this comparison.
