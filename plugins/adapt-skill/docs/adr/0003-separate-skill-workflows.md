# Separate adaptation, pruning and benchmarking in one plugin

In a [skill selection test](../../../../evals/adapt-skill/runs/20261226T004523Z-cross-842ba1/report.md), the model missed a natural pruning request but handled explicit invocations correctly. Since [skill selection relies on names](0002-names-only-skill-discovery.md), give each task its own skill in the `adapt-skill` plugin. Retire the old routing through `adapt-skill` so each workflow has one owner.

## Workflow boundaries

- `adapt-skill` creates independently maintained skills from upstream material. It calls `prune-skill` and discusses proposed exclusions in the adaptation interview.
- `prune-skill` combines static review and baseline testing by default, both during adaptation and when invoked directly. Users can choose either method alone.
- `benchmark-skill` runs independently or on behalf of either workflow. It owns case design, the shared runner, grading and archives. It can write reports and evidence while leaving evaluated skills unchanged. Live runs require separate confirmation of model configurations.

Both editing workflows use [shared static validation](../../references/static-validation.md) after edits. Each workflow checks its own dependencies and warns about missing helpers before falling back to direct checks. Static validation works without a benchmark runner. It has no standalone skill entry point. Benchmarking applies the same procedure to each distinct frozen non-baseline variant. One failed or incomplete required check blocks inference for the entire plan to avoid spending model calls on a broken comparison.

Keep shared guidance in the plugin's `references/` directory. Keep case design and runner instructions under `skills/benchmark-skill/references/` and the runner code under `skills/benchmark-skill/scripts/`. Each skill has its own `SKILL.md`. The plugin retains its name, documentation and evaluation suite.

Users can request baseline tests, skill selection tests, skill impact tests and change impact tests independently or in combination.

## How the skills work together

Pass source instructions, preferences, scope and model configurations through the conversation. Reuse settled decisions without asking again. Confirm the benchmark plan separately before each live run, including reruns.

`benchmark-skill` returns results, coverage gaps and limitations. Only `prune-skill` turns those findings into pruning recommendations, taking user preferences and safeguards into account. After a failed or incomplete required static check, the outermost workflow explains the finding, asks the user how to proceed and waits. This pause also applies after edits. If benchmarking infrastructure is unavailable, warn the user, complete static review and list untested instructions. Keep any guidance whose removal depends on missing results.

## Verify the split

Use only a change impact test for this comparison. Explicitly invoke the corresponding skill in each revision and keep the task, fixture and grading criteria identical. Compare adaptation, pruning and benchmark behavior. This test leaves automatic skill selection unmeasured.

Record each revision's exact invocation and expected activation. When the skill name changes, disclose the resulting fingerprint difference and report outcomes side by side. Reserve direct score comparisons for matching inputs and grading.

## What to test

Static review alone can justify recommending cuts to obvious duplication, contradictions and generic advice. Use the [baseline](../../GLOSSARY.md#what-varies-in-a-benchmark) to test every meaningful behavioral instruction, including guidance that looks useful during static review. Keep explicit user preferences and mandatory safeguards regardless of benchmark results.

Map each meaningful instruction to at least one independently graded criterion. Report any instruction that cannot be tested and explain why. Group related criteria in one realistic task when practical. Reuse cases, fixtures and grading criteria across compatible benchmark types.

Before confirmation, summarize coverage, model configurations and estimated job count. Offer to show the cases and let the user adjust them. Detailed review is optional.

Run fresh by default. Reuse prior results only with explicit permission after verifying that configurations, inputs, fixtures, criteria and graders match. Cite the original source and date.

One verified pass per criterion on each selected model configuration is sufficient by default. Allow repeated attempts on request and report attempt counts. Every requested repetition must have a verified pass to support removal. Retain the instruction if any verified attempt fails, even if the others pass. Stop testing that criterion on later configurations and continue testing independent criteria. Missing or unverified results cannot justify a cut.

## Reporting and history

Give each pruning recommendation an ID such as `P1`, the instruction and its source locations, the proposed action and the reason. Cite supporting benchmark results when available. Show line counts and estimated token counts before and after the proposed edits, including the reduction. Keep these estimates separate from measured runtime usage.

Present a static review in conversation unless the user requests a file or a benchmark run accompanies it. Save benchmark reports under `evals/runs/` at the evaluated plugin root or, for a standalone skill, at the skill root. During adaptation, store cases and run history under the destination's `evals/` directory and leave upstream sources unchanged. Exclude evaluation artifacts from benchmark installations.

Automatically compare current results with compatible historical runs without additional inference. Match cases, configurations and grading rules. Flag coverage changes and incompatible measurements. Comparing history does not authorize substituting old results for fresh attempts.

Keep the original recommendations and benchmark records intact. Record the user's selections and the edits actually applied separately, using the recommendation IDs.

## Edit approval

The editing workflow the user started presents the proposed changes and offers to apply all, some or none, unless the user explicitly delegated that choice upfront. A request to “remove unnecessary instructions” still calls for recommendations first. The same workflow applies and validates the chosen edits.

When adaptation calls pruning, pruning returns recommendations to the adaptation interview. This keeps the user from having to approve the same cuts twice.

After applying cuts, offer an optional change impact test against the pre-edit revision. Baseline testing alone cannot establish how the edited skill behaves. Run the test only if the user opts in.
