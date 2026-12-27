# How many naming examples help?

One example was the shortest version to pass all 70 checks. Three and five examples also passed. The zero-example version missed one exact-name check. These results support keeping one method example under the chosen rubric. They do not establish that a model needs an example to follow the convention.

| Examples | Sol low | Astra low | Packages with all checks passing across both models |
| --- | ---: | ---: | ---: |
| [0](variants/0.md) | 34/35 | 35/35 | 4/5 |
| [1](variants/1.md) | 35/35 | 35/35 | 5/5 |
| [2](variants/2.md) | 34/35 | 35/35 | 4/5 |
| [3](variants/3.md) | 35/35 | 35/35 | 5/5 |
| [5](variants/5.md) | 35/35 | 35/35 | 5/5 |

Each count retains the preceding examples. The first illustrates receiver capitalization, an underscore and an unexported method with an initialism. We used identifiers absent from the fixtures. Each model attempted each package once per version. This design cannot separate the number of examples from the particular examples chosen or estimate run-to-run variation.

## Two misses

- With zero examples, Sol named the ordinary queue test `TestJobQueue_nextID_NonEmpty`. The method criterion required the name to end in `nextID`. The suffix is valid for a distinct scenario. Without that exact-name requirement, zero examples would also have passed.
- With two examples, Sol searched for `^func .*udit`. It saw `newAudit` but missed the declarations of `CountRules` and `advisory.ruleID`. The resulting identifiers matched the rubric.

## Method and limits

We ran [five tasks](cases.md) on GPT-6.2 Sol low, then GPT-6.3 Astra low. All 50 scored sessions loaded `go:test-go` and read the naming section before editing. We checked seven criteria per task against [the fixtures](fixtures/) and [rubrics](checks/). A declaration read counted when the output showed the declarations before the model chose its edit. All 50 submissions passed a separate offline `go test -race -count=1 .`.

The [baseline](../20261227T182040Z-names-5946/report.md) used the same modules but different prompts and no plugin. This comparison explicitly invoked the skill. It measures adherence under that condition. Automatic selection, review, new tests and repository overrides remain outside this comparison.

We excluded the first 30 attempts after Codex populated a private plugin catalog during inference. We replaced those attempts and completed the remaining 20 with the catalog parent directory read-only except for the built-in skill staging directory and lock. We checked all visible skill paths and pinned files before and after each scored session. The [results](results.csv) include retries, session IDs, usage and criterion verdicts. The [environment](environment.json) records the hashes, installation and model order.

## Replay

Start with the destination commit in the environment file. Stage `plugins/go` without `evals`. Replace each of the three skills with its matching snapshot in [variants](variants/). Insert the selected numbered section and a blank line before "Assertions and fixtures" in `references/testing.md`. Rebuilding this way reproduced all five distribution hashes. Install the staged Go plugin through the local marketplace in a private profile for each job.
