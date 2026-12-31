## Confirm the benchmark plan

Summarize coverage, untestable instructions, model configurations in order and estimated job count before launch. Offer case inspection and edits without requiring detailed review. List available model IDs and supported efforts for unresolved choices. Offer the selected model configurations and dated previous settings as options. Ask the user to confirm every model and reasoning effort pair in execution order before each live run, including reruns. Wait for confirmation.

Run matched jobs for every selected installation and model configuration. Use sequential elimination only for explicit pruning cases. After the first verified failure, skip that criterion on later baseline jobs. Continue independent criteria. Resolve all baselines before running other variants. Skip jobs with no remaining criteria.

Design [realistic tasks and graders](case-design.md) before running. Map each meaningful instruction to at least one criterion. Group independent criteria in realistic tasks and reuse compatible cases and graders across test types. Keep domain-specific cases, fixtures, capability requirements and grading logic with the evaluated project.

For reruns, offer the archived inputs or the current suite if the choice is unclear. Treat history as reference material. Verify selected inputs against their recorded hashes before execution. Disclose missing or reconstructed inputs, including unpinned graders. Leave older runs intact. Never silently substitute current cases.

Run fresh unless explicitly asked to reuse verified results matching configurations, inputs, fixtures, criteria and graders. Cite reused evidence and original timestamps.

Pin revisions or content hashes before editing. Review third-party code. Use fresh sessions and identical disposable fixtures without secrets or external side effects.

## Validate the frozen variants

Stage each installation without evaluation material. Run [static validation](../../../references/static-validation.md) on the staged files before job preflight. Check applicable marketplace entries against the staging catalog. Record the findings, checks and exact variant digest with the run. Prepare the baseline from an empty source list.

If a variant fails or required evidence is missing, stop the whole plan before inference. Explain the affected checks, ask how to proceed and wait for the user’s reply. Never silently fix, drop or replace a variant. After an authorized repair, freeze and validate the changed inputs again.

## Prepare shared inputs before inference

Follow the [runner instructions](runner.md). Freeze the selected cases and graders. Check each distinct runtime with its command helpers and exercise required capabilities on disposable fixtures. Validate and install each distinct variant once. A shared setup failure blocks the plan.

Run controls once per distinct executable grader setup. Require an explicit verdict for the requested ID. Exercise a known passing input, an unknown ID and a known failing input where available. Record gaps. Block launch if controls fail.

## Run eligible jobs on demand

The driver validates matching jobs and repetition counts and follows the confirmed order. Pruning supplies the active criteria. Record skips without preparing a job when no criteria remain.

For each attempt create a private home and a fresh fixture. Mount the generated configuration and prepared installation read-only. Keep the host profile and grading files hidden. A job-specific setup failure invalidates the attempt. Exclude invalid attempts from comparisons and pruning decisions.

Use the same prompt across installations. Grade the final response and workspace immediately, including when Codex fails to discover an installed skill. A silent grader success, missing tool, timeout, crash or mismatched case ID leaves that criterion unverified. Record missing usage as a cost gap. Never rescore an archived attempt.

## Interpret the evidence

Compare matched outcome verdicts. A comparison with the empty baseline measures the impact of installing the skills and plugins. A comparison between revisions measures the impact of the change between them. State which installations the results cover and any gaps in the available verdicts.

## Archive the run

Use the project’s evaluation directory, defaulting to `evals/` at the plugin or standalone skill root. During adaptation use the destination project and leave upstream files intact. Before launching, reserve a new directory under `runs/` inside the evaluation directory. Name the directory with UTC start time and a unique suffix. Keep it outside the runner’s view. Freeze inputs before any edits or execution, including uncommitted and generated inputs. Preserve prior runs.

- `cases.md` — Snapshot only selected cases with stable IDs, one exact shared prompt per case, all grading criteria and fixture links. Keep IDs across edits and reordering. Give new cases new IDs.
- `fixtures/` — Save each clean starting workspace as data, including local instructions, build inputs and pending changes. Use relative paths and preserve file modes when relevant. Include setup steps and seeds. Exclude credentials, private traces and unrelated files. Mark unavailable inputs and rerun limitations explicitly.
- `checks/<id>/` — Freeze the case's grader, dependencies, configuration and rubric. Keep answers and checks outside the model's filesystem during inference.
- `environment.json` — Preserve the benchmark plan, including the confirmed configuration order, pinned revisions or content hashes, Codex and tool versions, requested model/effort pairs and any actual settings reported by the CLI, UTC times, installation and isolation evidence, and per-case hashes.
- `attempts/<attempt_id>.json` — Keep every recorded attempt including failures. Summarize them in `results.csv` for reporting. Link job, attempt and case IDs, skill variant, requested configuration, session ID and actual settings when available, ISO 8601 UTC start and finish, attempt status, criterion verdicts, observed usage and any replacement ID.
- `report.md` — Link the snapshots and results. Summarize by model configuration, report attempt counts, verified failures, gaps, invalid attempts and skips. For repeated cases, show passes over verified verdicts by repetition and flag criteria that both passed and failed within the same variant and configuration. List criteria with fewer than two verified verdicts separately. Return results and limitations to the caller. Leave pruning decisions to the pruning workflow. Link this report in the response.

Automatically compare compatible historical runs without extra inference. Check model configurations, pinned installations and the runner’s per-case fingerprints. Compare stable IDs, prompts, criteria, fixture hashes and grader hashes separately. Compare scores directly only for matching task inputs, grading and runtime conditions. Mark missing fingerprints as unknown. Treat cases outside a partial run as untested.
