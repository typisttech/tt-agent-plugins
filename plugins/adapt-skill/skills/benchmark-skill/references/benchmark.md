## Plan within the approved limits

Confirm the scope of any job and time limits. Track launches and elapsed time across the workflow, including retries. Before freezing cases, show the remaining limits, estimated duration, reserves and requested coverage. State the basis for time estimates. Include setup, grading and reporting. A budget never authorizes inference.

1. Reserve the entire requested final comparison across cases, variants, configurations and repetitions. Set aside a separate allowance for investigating failures or unclear results. Show both in jobs and seconds. Reserve zero for an omitted phase or the phase now being scheduled. Spend reserves only on their intended work.
2. Rank uncertain outcomes by the consequences of a wrong decision. Prefer evidence that could change the decision. Group cases that must stay together, including all scenarios needed for a pruning decision. Count shared cases once. Assume no skips.
3. If time permits preparation and history lookup, check the full agreed plan for reuse even with zero launches left. Otherwise stop and ask. Apply the [offline planner](runner.md#select-whole-case-groups) only to fresh work after that check. If reserves or required coverage cannot fit, offer revised limits or narrower scope. Identify untested outcomes. Obtain separate confirmation before freezing a fresh subset.
4. Before each fresh run, check the complete frozen schedule against the remaining allowance. Recheck elapsed time after preparation. Estimates guide selection. For a hard deadline, launch only if a conservative upper bound for the whole run fits. A per-job timeout alone cannot guarantee this. If unsure, stop and ask before launch.

After each fresh run, subtract [actual launches](runner.md#select-whole-case-groups), including failed executions. Skips, setup failures and historical results use no launches. Deduct actual elapsed time even when no jobs launch. If interrupted, account for launches before replanning. If the count is uncertain, keep the outstanding allocation reserved. Never publish a partial archive or resume an interrupted run.

## Refine a candidate

For iterative work, propose a fresh run for affected cases and closely related behaviors after each material change. Use the same matching rules within that subset. Record which question the run answers. Keep each run separate. Use the full matched suite only for the final candidate. Include all requested behaviors, even removed guidance. Never assemble the final comparison from refinement results.

## Confirm the benchmark plan

Summarize coverage, untestable instructions, model configurations in order and estimated job count before launch. Offer case inspection and edits without requiring detailed review. List available model IDs and supported efforts for unresolved choices. Offer the selected model configurations and dated previous settings as options. Agree on the requested plan before checking history.

Run matched jobs for every selected installation and model configuration. Use sequential elimination only for explicit pruning cases. After the first verified failure, skip that criterion on later baseline jobs. Continue independent criteria. Resolve all baselines before running other variants. Skip jobs with no remaining criteria.

For new or revised cases, follow [case design](case-design.md). Reuse compatible cases and graders across test types. Keep domain-specific cases, fixtures, capabilities and graders with the evaluated project.

For reruns, offer the archived inputs or the current suite if the choice is unclear. Treat history as reference material. Verify selected inputs against their recorded hashes before execution. Disclose missing or reconstructed inputs, including unpinned graders. Leave older runs intact. Never silently substitute current cases.

Pin revisions or content hashes before editing. Review third-party code. Use fresh sessions and identical disposable fixtures without secrets or external side effects.

## Validate the frozen variants

Stage each installation without evaluation material. Run [static validation](../../../references/static-validation.md) on the staged files before job preflight. Check applicable marketplace entries against the staging catalog. Record the findings, checks and exact variant digest with the run. Prepare the baseline from an empty source list.

If a variant fails or required evidence is missing, stop the whole plan before inference. Explain the affected checks, ask how to proceed and wait for the user’s reply. Never silently fix, drop or replace a variant. After an authorized repair, freeze and validate the changed inputs again.

## Prepare shared inputs before inference

Follow the [runner instructions](runner.md). Freeze the selected cases and graders. Check each distinct runtime with its command helpers and exercise required capabilities on disposable fixtures. Validate and install each distinct variant once. A shared setup failure blocks the plan.

Run controls once per distinct executable grader setup. Require an explicit verdict for the requested ID. Exercise a known passing input, an unknown ID and a known failing input where available. Record gaps. Block launch if controls fail.

## Choose the evidence

Default to a fresh baseline or impact evaluation. Check [history](runner.md#choose-one-source) in the project's runs directory. Offer matching originals by run ID and UTC time. Omit incompatible archives. Reject reuse if matching intact originals disagree on any verified criterion. Even a run with skips or gaps can block reuse. Only a complete original can supply results. Token differences alone do not conflict.

- For fresh execution, confirm every model and reasoning effort pair in order. Wait for separate approval before each live run, including retries.
- For reuse, wait for explicit authorization of one original. Recheck it against the full plan. Return the original report, run and attempt IDs, UTC times and evidence links. Label all measurements historical. Record no new benchmark usage or reports.
- If the chosen archive changes or lacks coverage, offer a separately approved fresh run of the whole plan. Never combine archives, resume a run, fill gaps or regrade results.

## Run eligible jobs on demand

The driver validates matching jobs and repetition counts and follows the confirmed order. Pruning supplies the active criteria. Record skips without preparing a job when no criteria remain.

For each attempt create a private home and a fresh fixture. Mount the generated configuration and prepared installation read-only. Keep the host profile and grading files hidden. A job-specific setup failure invalidates the attempt. Exclude invalid attempts from comparisons and pruning decisions.

Use the same prompt across installations. Grade the final response and workspace immediately, including when Codex fails to discover an installed skill. A silent grader success, missing tool, timeout, crash or mismatched case ID leaves that criterion unverified. Record missing usage as a cost gap. Never rescore an archived attempt.

## Interpret the evidence

For each completed pair, compare the criteria with verified verdicts on both sides. Show skips and unverified criteria separately. Compare token usage only when both attempts evaluated the same criteria. A comparison with the empty baseline measures the impact of installing the skills and plugins. A comparison between revisions measures the impact of the change between them. State which installations the results cover and any gaps in the available verdicts.

## Archive the run

Follow the project's evaluation layout. By default use `evals/` at the plugin or standalone skill root. During adaptation use the destination project. Before preparation reserve a new `runs/<UTC-time>-<unique-suffix>/` outside the sandbox. Freeze the selected prompts, criteria, fixtures, project instructions, grader definitions and dependencies. Include uncommitted inputs and file modes. Exclude credentials, private traces and unrelated files.

Use [fresh](runner.md#choose-one-source) to write the archive once. Return the report link. Report measured cached input, uncached input and output per attempt. A missing counter stays unknown. Compare the same case, model, effort and repetition across variants. Count usage once per attempt even when several criteria share it. Keep historical usage, current usage and static size estimates separate.
