## Plan within the approved limits

Confirm the scope of any job and time limits. Track launches and elapsed time across the workflow, including investigations. Before freezing cases, show the remaining limits, estimated duration, reserves and requested coverage. State the basis for time estimates. Include setup, grading and reporting. A budget never authorizes inference.

1. Reserve the entire requested final comparison across cases, variants, configurations and repetitions. Set aside a separate allowance for investigating failures or unclear results. Show both in jobs and seconds. Reserve zero for an omitted phase or the phase now being scheduled. Spend reserves only on their intended work.
2. Rank uncertain outcomes by the consequences of a wrong decision. Prefer evidence that could change the decision. Group cases that must stay together, including all scenarios needed for a pruning decision. Count shared cases once. Assume no skips.
3. For holdouts and investigations, go straight to the [offline planner](runner.md#select-whole-case-groups) without budgeting or performing archive lookup. For other plans, check the full request for reuse before planning fresh work, even with zero launches left. If that check cannot fit the remaining time, stop and ask. If reserves or required coverage cannot fit, offer revised limits or narrower scope. Identify untested outcomes. Obtain separate confirmation before freezing a fresh subset.
4. Before each fresh run, check the complete frozen schedule against the remaining allowance. Recheck elapsed time after preparation. Estimates guide selection. For a hard deadline, launch only if a conservative upper bound for the whole run fits. A per-job timeout alone cannot guarantee this. If unsure, stop and ask before launch.

After each fresh run, subtract [actual launches](runner.md#select-whole-case-groups), including failed executions and agent judgments. Skips, setup failures and historical results use no launches. Deduct actual elapsed time even when no jobs launch. If interrupted, account for launches before replanning. If the count is uncertain, keep the outstanding allocation reserved. Keep the [interruption summary](runner.md#handle-interruptions). Never publish a partial archive or resume an interrupted run.

## Declare regression gates

Before any impact evaluation, freeze a gate for each behavior, ordered variant comparison and model and effort pair. Record its ID, risk, required scenarios, case and criterion IDs, repetitions and expected evidence. Cover removed guidance too. Keep the plan, exposure history and subsequent decisions in `decisions/<id>.md` under the project's evaluation directory, outside installations and archives. Append changes and reasons. Never narrow a gate after seeing results.

## Refine a candidate

Before iterative refinement, reserve distinct unseen holdouts for the requested behaviors and budget them in the final comparison. Have an isolated author or the user seal prompts, fixtures and grading details separately. Show the refiner only IDs, coverage and costs. Exclude prior cases, rewordings and scenarios used for pruning or investigation. If isolation or funding fails, report the gap and ask before proceeding.

Record each reservation, exposure and replacement by ID and scenario. Verify the sealed inputs and their exposure history before use. Treat unknown history as exposure. Run holdouts only after freezing the final candidate. Retire them on use or disclosure, including inspection by the refiner. Keep their evidence. Replace leaks before testing and reserve fresh replacements before further refinement. Never count history as unseen coverage.

For iterative work, propose a fresh run for affected cases and closely related behaviors after each material change. Use the same matching rules within that subset. Record which question the run answers. Keep each run separate. Use the full matched suite only for the final candidate. Include all requested behaviors, even removed guidance. Never assemble the final comparison from refinement results.

## Confirm the benchmark plan

Summarize coverage, untestable instructions, model configurations in order, job count and [maximum launches](runner.md#select-whole-case-groups) before launch. Include every planned agent judgment in the launch total and reserves. For ordinary cases, offer case inspection and edits without requiring detailed review. List available model IDs and supported efforts for unresolved choices. Offer the selected model configurations and dated previous settings as options. Agree on the requested plan before case selection or any reuse check.

Run matched jobs for every selected installation and model configuration. Use sequential elimination only for explicit pruning cases. After a verified failure, finish the current configuration. Skip that criterion only on later baseline configurations. Continue independent criteria. Resolve all baselines before running other variants. Skip jobs with no remaining criteria.

For new or revised cases, follow [case design](case-design.md). Reuse compatible cases and graders across test types only where distinct scenarios are not required. Keep domain-specific cases, fixtures, capabilities and graders with the evaluated project.

For ordinary reruns, offer the archived inputs or the current suite if the choice is unclear. Disclose missing or reconstructed inputs, including unpinned graders. Leave older runs intact. Never silently substitute current cases.

For historical comparisons, check case IDs, prompts, criteria, fixture and grader hashes, model configurations, pinned installations and runtime versions. Mark missing fingerprints unknown and omitted cases untested.

Pin revisions or content hashes before editing. Review third-party code. Use fresh sessions and identical disposable fixtures without secrets or external side effects.

## Validate the frozen variants

Stage each installation without evaluation material. Run [static validation](../../../references/static-validation.md) on the staged files before job preflight. Check applicable marketplace entries against the staging catalog. Record the findings, checks and exact variant digest with the run. Prepare the baseline from an empty source list.

If a variant fails or required evidence is missing, stop the whole plan before inference. Explain the affected checks, ask how to proceed and wait for the user’s reply. Never silently fix, drop or replace a variant. After an authorized repair, freeze and validate the changed inputs again.

## Prepare shared inputs before inference

Follow the [runner instructions](runner.md). Freeze the selected cases and graders. Check each distinct runtime, command helpers, provider settings and required variables offline. Exercise required capabilities on disposable fixtures. Validate and install each distinct variant once. A shared setup failure blocks the plan.

Run controls once per distinct executable grader setup. Require an explicit verdict for the requested ID. Exercise a known passing input, an unknown ID and a known failing input where available. Record gaps. Block launch if controls fail.

## Choose the evidence

Require fresh runs for holdouts and investigations. Skip history lookup for those plans. For other plans, default to fresh execution and check [history](runner.md#choose-one-source) in the project's runs directory. Offer matching originals by run ID and UTC time. Omit incompatible archives. Reject reuse if matching intact originals disagree on any verified criterion. Even a run with skips or gaps can block reuse. Only a complete original can supply results. Token differences alone do not conflict.

- Before fresh execution, verify both configuration confirmation and launch approval. For each investigation approved in advance, record the explicitly confirmed ordered model and effort pairs and the separate approval of that run, scope and cap. Ask again if anything changed or either approval is missing. Never infer consent from a budget, edit approval or prior run.
- For reuse, wait for explicit authorization of one original. Recheck it against the full plan. Return the original report, run and attempt IDs, UTC times and evidence links. Label all measurements historical. Record no new benchmark usage or reports.
- If the chosen archive changes or lacks coverage, offer a separately approved fresh run of the whole plan. Never combine archives, resume a run, fill gaps or regrade results.

## Run eligible jobs on demand

Use the [runner](runner.md#run-fresh-jobs) to enforce launch and time limits. It checks matching jobs and repetitions and follows the confirmed configuration order. Pruning supplies the active criteria. Record skips without preparing a job when no criteria remain.

For each attempt create a private home and a fresh fixture. Mount the generated configuration and prepared installation read-only. Keep the host profile and grading files hidden. A job-specific setup failure invalidates the attempt. Exclude invalid attempts from comparisons and pruning decisions.

A silent grader success, missing tool, timeout, crash or mismatched case ID leaves that criterion unverified. Record missing usage as a cost gap. Never rescore an archived attempt.

## Archive a fresh run

Follow the project's evaluation layout. By default use `evals/` at the plugin or standalone skill root. During adaptation use the destination project. Before preparation reserve a new `runs/<UTC-time>-<unique-suffix>/` outside the sandbox. Freeze the selected prompts, criteria, fixtures, project instructions, grader definitions and dependencies. Include uncommitted inputs and file modes. Exclude credentials, private traces and unrelated files.

Use [fresh](runner.md#run-fresh-jobs) to write the archive once. Return the report link. Report measured cached input, uncached input and output per attempt. A missing counter stays unknown. Compare the same case, model, effort and repetition across variants. Count usage once per attempt even when several criteria share it. Keep historical usage, current usage and static size estimates separate.

## Interpret the evidence

Report each gate separately in the decision record. Use [classify_gate](../scripts/benchmark_archive.py) with one fresh or authorized original. Map each case and criterion pair to its predeclared repetition count. Check holdout eligibility separately. For example, compare grouping on two release tasks.

```python
from benchmark_archive import classify_gate

members = {("release", "group"): 2, ("migration", "audience"): 1}
result = classify_gate(benchmark, attempts, ("model", "low"), "old", "new", members)
```

Any verified pass to fail is **regressed**, even with gains or gaps. Otherwise missing required coverage, including unseen holdouts, is **inconclusive**. With complete evidence, any fail to pass is **improved**. Equal outcomes are **preserved**. Show persistent failures, skips, invalid attempts and unverified criteria. Cite run and attempt evidence. Compare tokens only for equal scope. Never offset a loss with totals, savings or later passes.

Record acceptance, reasons and any explicit approvals by gate ID separately from the verdict. Never clear an inconclusive gate. For regressions apply the strictest applicable rule.

- Block losses of explicit preferences or mandatory safeguards without exception.
- Block other high-risk losses unless the user explicitly accepts each regression ID after seeing its risk and evidence. Delegation and cut approval do not count.
- Investigate subtle losses before deciding. Keep unresolved ones blocked.
- Weigh routine losses against concrete benefits. Record the tradeoff and decision.

## Investigate failures

Automatically inspect failures and unclear results. Check setup, grading evidence and matched outcomes before attributing a cause. Respect validation stops. Within [explicit approvals](#choose-the-evidence) and remaining investigation reserves, test the suspected cause with distinct scenarios, matched variants and fresh sessions. Launch covered investigations without asking again. Keep planned repetitions separate from follow-up work.

Use a new archive per investigation. Link each finding to the initial failure. Never retry inside an archive, replace a failure or pool runs. If further work needs approval or capacity, report what remains uncertain and ask. Investigation cannot qualify a failed pruning cut.
