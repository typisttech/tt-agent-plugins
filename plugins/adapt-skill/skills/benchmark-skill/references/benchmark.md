# Benchmark procedure

## Choose the evidence source

Plan a fresh run by default. When the user authorizes reuse from a selected archive, follow the [archive reuse steps](runner.md#reuse-a-selected-archive). List the gaps and confirm any live jobs to fill them.

For a fresh rerun, offer the archived inputs or the current suite if the choice is unclear. Use the selected inputs. Verify archived inputs against their recorded hashes. Identify missing or reconstructed inputs, including unpinned graders.

## Plan the evaluation

Design [realistic tasks and graders](case-design.md) before running. Map each meaningful instruction to at least one criterion. Group independent criteria in realistic tasks and reuse compatible cases and graders across test types. Keep domain-specific cases, fixtures, capability requirements and grading logic with the evaluated project.

Pin revisions or content hashes before editing. Review third-party code. Use identical disposable fixtures without secrets or external side effects.

Before a live run or rerun, show the coverage, untestable instructions, ordered model configurations, and estimated job count. Offer case inspection and edits. For open choices, list supported models and efforts. Include selected settings and dated prior settings among the options. Wait for confirmation of each model and effort pair in execution order.

## Validate the frozen variants

Stage each installation without evaluation material. Run [static validation](../../../references/static-validation.md) on the staged files before job preflight. Check applicable marketplace entries against the staging catalog. Record the findings, checks and exact variant digest with the run. Prepare the baseline from an empty source list.

If a variant fails or required evidence is missing, stop the whole plan before inference. Explain the affected checks, ask how to proceed and wait for the user’s reply. Never silently fix, drop or replace a variant. After an authorized repair, freeze and validate the changed inputs again.

## Prepare shared inputs before inference

Follow the [runner instructions](runner.md). Freeze the selected cases and graders. Check each distinct runtime with its command helpers and exercise required capabilities on disposable fixtures. Validate and install each distinct variant once. A shared setup failure blocks the plan.

Run controls once per distinct executable grader setup. Require an explicit verdict for the requested ID. Exercise a known passing input, an unknown ID and a known failing input where available. Record gaps. Block launch if controls fail.

## Run live jobs

Run matched jobs for each selected installation and model configuration. The driver validates job counts and follows the confirmed order. For explicit pruning cases, finish the baselines before any other variant. After the first verified failure, skip that criterion on later baseline jobs and continue the other criteria. Record a skipped job when no criteria remain.

For each attempt, start a fresh session with a private home and a fresh fixture. Mount the generated configuration and prepared installation read-only. Keep the host profile and grading files hidden. A job-specific setup failure invalidates the attempt. Exclude invalid attempts from comparisons and pruning decisions.

Use the same prompt across installations. Grade the final response and workspace immediately, including when Codex fails to discover an installed skill. A silent grader success, missing tool, timeout, crash or mismatched case ID leaves that criterion unverified. Record missing usage as a cost gap. Never rescore an archived attempt.

## Interpret the evidence

Compare matched outcome verdicts. A comparison with the empty baseline measures the impact of installing the skills and plugins. A comparison between revisions measures the impact of the change between them. State which installations the results cover and any gaps in the available verdicts.

## Archive the run

Use the project’s evaluation directory, defaulting to `evals/` at the plugin or standalone skill root. During adaptation use the destination project and leave upstream files intact. Before launching, reserve a new directory under `runs/` inside the evaluation directory. Name the directory with UTC start time and a unique suffix. Keep it outside the runner’s view. Freeze inputs before any edits or execution, including uncommitted and generated inputs. Preserve prior runs.

- `cases.md` — Snapshot only selected cases with stable IDs, one exact shared prompt per case, all grading criteria and fixture links. Keep IDs across edits and reordering. Give new cases new IDs.
- `fixtures/` — Save each clean starting workspace as data, including local instructions, build inputs and pending changes. Use relative paths and preserve file modes when relevant. Include setup steps and seeds. Exclude credentials, private traces and unrelated files. Mark unavailable inputs and rerun limitations explicitly.
- `checks/<id>/` — Freeze the case's grader, dependencies, configuration and rubric. Keep answers and checks outside the model's filesystem during inference.
- `environment.json` — Preserve the benchmark plan, including the confirmed configuration order, pinned revisions or content hashes, Codex and tool versions, requested model/effort pairs and any actual settings reported by the CLI, UTC times, installation and isolation evidence, and per-case hashes.
- `attempts.txt` and `attempts/<attempt_id>.json` — Keep the attempt inventory and each fresh attempt record, including failures. The inventory identifies attempts whose records are missing.
- `reuse.json` — Keep the authorized archive selections, reviewed gaps, and pruning rows. Use the same prepared benchmark to fill approved gaps and report both sources.
- `results.csv` and `report.md` — [Generate both reports](runner.md#write-the-report). Review verdicts and measured usage together. Keep instruction-size estimates in the adaptation or pruning record. Report limits and link `report.md` in the response. Leave pruning decisions to the pruning workflow.

Automatically compare compatible historical runs without extra inference. Check model configurations, pinned installations and the runner’s per-case fingerprints. Compare stable IDs, prompts, criteria, fixture hashes and grader hashes separately. Compare scores directly only for matching task inputs, grading and runtime conditions. Mark missing fingerprints as unknown. Treat cases outside a partial run as untested.
