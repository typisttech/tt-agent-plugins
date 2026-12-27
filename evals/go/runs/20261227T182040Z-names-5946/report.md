# Go test naming baseline

Sol missed at least one case for each naming rule. It omitted the required receiver prefix in four of five packages. Both models changed existing subtest labels even though all 20 submissions passed an independent `go test -count=1 .`.

We ran GPT-6.2 Sol at low effort first, then GPT-6.3 Astra at low effort. Each model received [five package renames and five repository overrides](cases.md). Once Sol failed a criterion in a case, we skipped that criterion for Astra. The denominators differ, so these results cannot rank the models.

| Criterion | Sol passes / scored | Astra passes / scored | Astra skipped |
| --- | ---: | ---: | ---: |
| Inspect declarations before editing | 2/5 | 0/2 | 3 |
| Private function | 3/5 | 3/3 | 2 |
| Public function | 3/5 | 2/3 | 2 |
| Receiver and underscore | 1/5 | 0/1 | 4 |
| Exact method spelling | 2/5 | 1/2 | 3 |
| Scenario suffix | 1/5 | 1/1 | 4 |
| Subtest label | 9/10 | 8/9 | 1 |
| Repository override | 3/5 | 3/3 | 2 |

## Evidence

The [results](results.csv) record final identifiers, subtest labels, criterion verdicts, session IDs and measured token usage. The [environment](environment.json) records the configurations, input hashes and preflight checks. Each [fixture](fixtures/) has a matching [rubric](checks/).

Sol inspected the declarations before editing audit and billing. In audit, the read succeeded before a separate search in the same command returned a nonzero status. Sol read only test code before editing auth, storage and queue. In audit and billing, Astra issued the read and a predetermined edit in one command. It could not inspect the output before choosing the names.

Sol appended details to the required local names in audit and storage. It changed `s3 path` to `preserves path` in storage. Astra changed `round cents` to `whole dollars` in billing.

## Scope and retries

Of 61 attempts, 20 qualified for grading. The replacement column links each excluded attempt to its retry.

- One Sol session received HTTP 401 before inference. We restored the sandbox proxy settings.
- We excluded ten Sol sessions because the inner sandbox restricted writes to the Go cache. We mounted a private writable cache under `/tmp` and tested it inside the inner sandbox.
- We excluded twenty sessions because Codex could download an unrelated plugin catalog after preflight. A first attempt to block the catalog left temporary clones in two workspaces. We excluded that entire batch of ten Sol sessions.
- For the final run, we mounted the catalog parent directory read-only except for the built-in skill staging directory and lock. We checked every skill path and pinned file hash after each session.

Each valid session used a fresh workspace and profile. We checked the initial prompt, instructions, model, effort and four built-in skills against the preview. No Go plugin was available. The baseline measures unaided renames. It cannot establish skill selection, adherence, improvement, or behavior when writing or reviewing tests. No earlier Go run used these case IDs.
