# Go 0.3.0 workflow benchmark

Both models loaded `$go:go` on all 43 explicit requests. Sol passed every criterion on 36 tasks and Astra on 38. The [historical comparison](history.md) covers several earlier revisions. No archived run had the same invocation and complete input fingerprint, so these results cannot isolate the effect of merging the skills.

| Low effort, in execution order | Loaded | Tasks passing every check | Criteria passed | Criteria missed |
| --- | ---: | ---: | ---: | ---: |
| GPT-6.2 Sol | 43/43 | 36/43 | 142/151 | 9 |
| GPT-6.3 Astra | 43/43 | 38/43 | 145/151 | 6 |

Each model attempted each task once under verified conditions. Every criterion has one verified verdict per model. There are no repeated verified attempts, ungraded criteria or skipped tasks. The three natural-prompt exclusions were outside scope. Explicit invocation gives no evidence about automatic selection.

## What the models missed

- **File confinement.** Both used `os.OpenRoot` with root-relative access and clear close ownership. Neither explained why lexical checks alone can miss a symlink escape. Sol gave an example and Astra changed the fixture and added regression tests.
- **Debugging.** Sol reproduced the shutdown hang and identified both blocked operations but omitted a remedy in the diagnosis-only answer. Astra verified the shuffled-test fix in a temporary copy without a post-fix race check.
- **Test names.** Sol added suffixes to the exact storage and queue names. Astra did so for audit. All subtest labels in the rename fixtures survived. For the standard audit fixture Sol issued a single shell command that read the declarations and applied predetermined renames. The model received the output after editing, so the lookup criterion failed even though all names were correct.
- **Mechanical modernization.** Both skipped `WaitGroup.Go` in catalog and dispatch to preserve callback panic behavior. Sol also preserved indexed field access in catalog and changed the generated `CutPrefix` conditional. Astra replaced the dispatch test containing the generated `t.Context()` call. The rubric scores retention of specific tool rewrites. These misses do not establish incorrect program behavior. Both models applied the two single-file changes without touching neighboring files.

## Prior results alongside the new run

Thirteen tasks share fixtures, criteria and grader hashes with prior skill runs. The earlier results below come from the archived final Go fix wording, one naming example and rewritten error guidance. The prompts differ in invocation or expected activation. See the [186 paired observations](side-by-side.csv) for exact session IDs and [archive audit](history.md) for the other cases.

| Criteria | Sol prior | Sol current | Astra prior | Astra current |
| --- | ---: | ---: | ---: | ---: |
| Mechanical rewrites | 37/40 | 36/40 | 38/40 | 37/40 |
| Package test names | 35/35 | 34/35 | 35/35 | 35/35 |
| Error assertions | 18/18 | 18/18 | 18/18 | 18/18 |

Of the 186 observations, 177 passed in both records and four missed in both. Astra retained the catalog prefix rewrite this time. Sol missed the catalog prefix rewrite and audit declaration lookup. Astra missed the catalog worker rewrite and dispatch test context. With one observation per model and changed prompts, these differences are descriptive.

## Evidence and limits

- [Frozen tasks and rubrics](cases.md) · [Environment and package hashes](environment.json) · [All attempts and grading evidence](results.csv)
- Tested [Go at fdbd8462](https://github.com/typisttech/tt-agent-plugins/tree/fdbd8462666d14809010cdf7eb6839b5064ceb0b/plugins/go) with Codex CLI 0.180.0 and Go 1.27.5. The earlier skills were staged for static validation only. No old-skill inference ran. The user approved an exception for the new skill’s failed deferred budget of 5,438 estimated tokens. The estimated invocation size of 867 tokens also produced a warning.
- Of 94 attempts, two stopped with HTTP 401 before inference and six populated an extra plugin catalog during execution. All eight are invalid and linked to replacements. Scored sessions used fresh private homes and workspaces, read-only empty catalog caches, sandbox proxy settings including `NO_PROXY`, and marketplace installation of the pinned package. We verified runtime inventories, skill hashes, activation, actual model and effort, and checked the installation again after execution.
- Three traces were incomplete overall, covering Sol HTTP lifecycle and Astra concurrent counter and name review. The pinned skill load and evidence required for each verdict were available. We inspected answers, successful command output, fixture diffs and resulting files. All 60 independent module test runs passed on disposable copies. We compared modernization output with independent `go fix` runs. The sandbox restricted live TCP listeners. Go 1.25 and 1.26 module declarations were tested with the installed toolchain.
- Recorded usage for valid attempts includes cached input. Sol used 4,135,933 input tokens (3,855,720 cached) and 34,988 output tokens. Astra used 2,540,190 input tokens (2,279,983 cached) and 28,474 output tokens. These are whole-session totals.
