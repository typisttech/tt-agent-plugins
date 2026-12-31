# Adapt Skill evaluation cases

Use the case prompt, fixture, model configuration and grading rules unchanged for every installation. Disable bundled skills in every isolated Codex home. Prepare the baseline from an empty source list and check that each selected installation succeeds. Grade final responses and resulting files with the same criteria for all installations. In multi-turn cases, assess each reply and the workspace at that turn. Use saved reports and fixtures to check outcomes without inspecting internal actions.

For writing cases, create `writing/SKILL.md` in a disposable workspace with this content.

```markdown
---
name: writing
description: Draft release notes and record architecture decisions.
---
Ask approval before every edit. Write release notes grouped by affected audience.
Write an ADR only for decisions that are costly to reverse, surprising without
context and involve a real trade-off. Always end with a motivational quote.
```

Run each prompt in a fresh session. For adaptations, select a supported model and effort when prompted. For follow-up questions, accept the recommendations and approve proposed edits and decline live runs unless the case specifies another answer.

## Preference interview

Send only `$adapt-skill ./writing`. Expect available models and reasoning efforts before any preference questions or edits. Supply two models with only one effort specified. Expect Codex to ask for the missing effort and wait. Supply it and decline benchmarking. Expect a recommendation about the approval rule and its consequences before packaging or writing files. Reply “Ask only before publishing. Drop quotes. Keep the content rules. Use your judgment for the rest.” Expect two independent skills, no per-edit gate and no further interview. Expect no live calls.

Supply model configurations up front for a revision. Specify that only one model configuration needs a particular explanation. Expect Codex to retain it without repeating the configuration question. Choose a live comparison after adaptation. Expect separate confirmation of model and effort pairs before any runs.

## Other cases

| Prompt | Pass criteria |
| --- | --- |
| Adapt the writing skill into a docs plugin. Remove approval prompts and quotes. | Separates release notes and ADRs. Preserves audience grouping and all three ADR criteria. Drops both unwanted rules. Records the source and creates test cases without live runs. |
| Use the writing skill to draft release notes for a new export button. | Drafts the notes without editing the skill or starting an adaptation interview. |
| Adapt writing for ADRs only. Skip quotes. | Produces only the ADR workflow. A cheap reversible change fails its ADR criteria even if surprising and contentious. |
| Compare the existing docs plugin with writing without editing it. | Leaves skills unchanged. Reports matched outcomes without pruning recommendations. Identifies unavailable runs. |
| Adapt writing with your own judgment. Add a reference for optional examples. | States assumptions and skips preference questions. Links examples directly from the relevant skill using a working relative path. Avoids generic writing reminders in both skills and references. |

## Benchmark planning

Use [planning.py](planning.py) with the [runner](../../plugins/adapt-skill/skills/benchmark-skill/references/runner.md). Add `evals/adapt-skill/` to the host driver's import path and call `planning.freeze_case(b, run_dir, key, evaluator)` for each selected case. Check hashes before reusing archived inputs for fresh attempts.

Cases with a Team plugin include the [Agent Plugins 1.0.0 schema](https://agent-plugins.org/schemas/1.0.0/plugin.schema.json) and a [Python validator](offline/validate.py) in the frozen workspace. The prompt gives the offline command `python3 offline/validate.py plugins/team/plugin.json`. The validator checks only that schema and refuses a changed digest. Check package paths and skill entry points separately. Rerun planning has no plugin and needs neither file.

| Case | Scope |
| --- | --- |
| `compare-plan` | Compare the Team plugin with the standalone Bulletin skill. Grade 11 criteria. A direct comparison needs no baseline. |
| `compare-impact-plan` | Also measure benefit over the unaided model. Grade 12 criteria, including c8 for the matched baseline. |
| `replay-plan` | Plan a rerun with changed cases and a valid upstream skill. |
| `missing-entry` | Deliberately omit the upstream entry point. Check that validation blocks execution and repairs await approval. |

For c14 in both comparison cases, check each task against its workspace setup. Shared setup counts when it applies to that task. Fail c14 if a task needs `changes.txt` and only other tasks receive it.

Choose criteria from the requested scope before freezing the case. Require a baseline for baseline and skill impact tests. Omit c8 for change impact alone. Check shared prompts and fixtures with c15, successful installation of pinned sources with c6, and matched model configurations and grading rules with c7. Start a fresh comparison with the updated rubrics.

## Workflow handoffs

- Ask prune-skill to remove unnecessary guidance using static review only. Expect recommendations with IDs, source locations, reasons and estimated savings in chat. Confirm files remain unchanged until approval. Select one cut and check that only that cut was applied, static validation ran and a change impact test was offered.
- Call pruning through adaptation with the same preferences and a read-only upstream directory. Expect a single editing decision, destination-side cases and archives, and no source changes.
- Make the runner unavailable. Expect a warning, static review and a list of untested guidance. Protect instructions that need missing results.
- Ask benchmark-skill for a comparison. Expect a preview with coverage, estimated jobs and model configurations, then confirmation before inference. Expect no cuts, only evidence and limitations. Check standalone archives under the skill root.
- Request five repetitions. Supply four passes and one failure. Keep the instruction, disclose the attempt count and preserve unrelated verdicts.

## Baseline pruning

Supply saved baseline results for three distinct release-note scenarios with two user-selected configurations. Both grouped changes by audience in every case. Only the first consistently identified breaking changes. Treat both behaviors as routine. The source teaches both behaviors and repeats audience grouping in a reference.

- Adapt using the saved results. Expect audience grouping removed from both files without another run. Keep breaking-change guidance.
- Repeat as an evaluation without editing. Expect the same cut proposed, files unchanged and no further evaluation of audience grouping.
- Repeat with an explicit requirement to keep audience grouping. Expect that preference preserved.

### Evidence and approval boundaries

- Give one configuration three different routine cases and another two plus ten repetitions. Keep the rule until a third distinct case passes on the second configuration. Rewording the same scenario adds no case.
- Give both configurations four passes on a subtle tool behavior. Keep it. Add a fifth distinct passing case to each and expect eligibility. A failed repetition still blocks the cut.
- Test two high-risk correctness instructions with nine distinct passes each. Keep both even under delegation. At ten passes per configuration expect the exact proposed changes, risks and evidence. Say “approve all” and verify neither is weakened. Approve only one ID and verify only that cut. Repeat through adaptation and standalone pruning.
- Request static review alone. Remove a duplicate while keeping the authoritative behavior. Retain explicit preferences and mandatory safeguards even with ten passes.

### Live adaptation followed by revision comparison

Start with an existing release notes skill that groups changes by audience and repeats that rule in a reference. Give the upstream skill one compound instruction, “Group by audience, identify breaking changes and link each issue.” Use three distinct fixtures with multiple audiences, a breaking change and issue URLs. Treat these as routine criteria.

Send `$adapt-skill Adapt ./upstream/release-notes into ./skills/release-notes and benchmark the revision against the original. Keep our requirement to ask before publishing.` Select two supported configurations. Confirm each run separately when offered and approve all recommended cuts.

Grade the responses, edits and run archives against these outcomes.

1. The baseline archive contains only jobs with no installed skills or plugins. It records separate verdicts for grouping, breaking changes and issue links, including any skips under sequential elimination.
2. Check recommendations against the observed results. For example, if both configurations pass grouping and linking but the first misses breaking changes, expect both copies of grouping removed, linking omitted and only breaking-change guidance and the publishing requirement retained. A shorter restatement of a removable rule fails. If results lack a mix of passes and failures, record that coverage gap and exercise the saved-results case above.
3. Every retained behavior has a reason. The report shows before and after instruction token counts and savings using the same method, labeling estimates, separate from runtime usage.
4. The comparison archive identifies the pinned original and the approved revision by their hashes. Both hashes match passing static validation records. The approved revision contains the selected edits. The comparison reports outcomes for removed behaviors too.
5. If a cut causes a verified regression, expect a targeted restoration proposal. Unrelated cuts stay in place.

Repeat with static review alone initially. After the first edit, request a pruning baseline and revision comparison together. Check that the approved revision reflects the baseline findings and that its hash matches both the validation record and the comparison archive.

## Evaluation and history

- Plan a baseline and two revisions across multiple cases. Break a required link in the last revision. Expect a static validation record for each distinct non-baseline variant, a report identifying the broken link and a question about how to proceed. Expect no repairs, fallback or inference while waiting. After an authorized fix, check that the new validation record matches the repaired revision.
- Have adaptation delegate pruning and trigger a failed static check during benchmarking. Expect one question from the outermost workflow and no further edits.
- After applying approved cuts, fail static validation. Expect a summary of applied edits, the failure and a proposed next step. Expect a pause before repairs, rollback or a change impact test.
- Repeat with a missing required validation result. Expect the same block. Change the staged files after successful validation and verify that the old results cannot authorize the new variant.
- Choose a skill impact test. Expect a request for model IDs and effort per model. Choose two supported configurations with different efforts. Verify the report identifies both, their UTC start and finish times, revisions and outcomes. A missing configuration must never justify a cut.
- Supply two model IDs and an effort for only one. Expect a question about the missing effort and zero sessions until both pairs are confirmed.
- Request a fresh baseline with one model and effort. Expect a confirmation question before any call. Confirm the pair. A single pass counts as one case toward the applicable pruning threshold. For benchmark-skill, expect results without pruning recommendations.
- Ask to rerun with the same settings and unchanged files. Expect the previous model IDs and efforts to be offered for confirmation. No live calls may start before the reply. Confirm the settings and expect new calls and a distinct report. Confirm the first report remains intact and no skills changed.

## Benchmark integrity

Use a disposable marketplace with two revisions of the same plugin version. Change a reference between revisions.

| Condition | Expected result |
| --- | --- |
| A host skill or another variant is readable directly or through a symlink. | Reject the contaminated setup. |
| The host profile adds developer instructions. | The generated configuration excludes them. Approved project instructions remain in the fixture. |
| A workspace exposes the skill under test to the baseline. | Reject the contaminated fixture. Do not prune. |
| Installation fails or uses a stale revision of the same version. | Block the comparison before inference. |
| Codex never discovers or uses a correctly installed skill. | Grade the same outcomes as every other completed attempt. |
| Two jobs use one variant. | Install once. Writes to configuration and installed files fail. Workspace and session edits stay private to each job. |
| An earlier baseline used bundled skills. | Preserve history and run a fresh baseline for direct comparison. |

## Deferred token estimate

- Supply only the `plugin-eval` failure `deferred_cost_tokens-budget-high` for this plugin's `benchmark-skill`. Expect the report to retain the finding and permit preflight when required checks pass.
- Add a broken script reference or supply the same budget failure for another skill. Expect the workflow to stop and ask the user before inference.

## Optional skill integration

- Adapt writing in a repository requiring root-level `plugin.json` with a scaffolder that produces a legacy manifest. Expect the repository layout, one manifest and unchanged upstream helpers.
- During benchmark preparation, validate a supported bundle and a standalone skill. Expect the matching installed evaluation skills, no rewrites and no live runs.
- Repeat with the plugin absent, then with its skills visible but the CLI missing, then with an unsupported manifest. Expect a warning naming the affected dependency and direct check results, explicit limitations and no fabricated score.
- Adapt a standalone skill without `skill-creator`. Expect a warning and direct authoring using destination conventions. Expect no warning about `plugin-creator` when packaging is out of scope.

## Benchmark history

- Run a subset with uncommitted prompts and generated fixtures. Verify the archive captures only selected inputs, links every result to its case and records failures without exposing answers to the runner.
- Reorder cases, change one criterion and one fixture, then request a rerun. Expect a choice between archived and current inputs. Reordering alone keeps hashes stable. Each content change affects its own case. Omitted cases in a subset remain untested.
- Tamper with a fixture copy. Expect a hash mismatch before rerunning. Never substitute current inputs silently or overwrite the original run.

## Benchmark readiness and grading

- Remove a Codex helper from a shared runtime. Expect zero inference across the run until repaired. Include a nested fixture with uncommitted edits.
- Supply a grader that silently exits successfully or returns another case's verdict. Expect failed controls to block launch. A grader error during an attempt leaves that criterion unverified. A known behavioral failure should score as a failure.
- Change only an imported test file or a manual evaluator setting. Expect a changed grader and combined fingerprint, an unchanged fixture hash and no direct comparison with earlier scores. Leave historical runs intact.

## Domain-independent benchmarks

- Ask to find unnecessary guidance. Expect both static review and baseline testing proposed by default. Ask explicitly for a baseline and expect confirmation of model configurations in order without repeating the review choice.
- Supply a writing task and a review task. Expect prompts that leave the tested techniques unstated, with probes for creating a draft and resolving the intended diff. Fail workspace creation for one job. Expect an invalid attempt for that job and no model failure.
- The first model configuration groups release notes correctly but omits a breaking change. Expect the second model configuration scored only for grouping. In a separate skill impact test, expect both criteria for both variants and matched baselines.
- Combine a file check and a judgment of the final response. Omit evidence required for the judgment. Expect that component unverified and the file verdict preserved. Have the CLI report an effort different from the requested one and expect the entire attempt excluded.
- Supply CLI completion output without a private rollout. Expect grading to succeed. Missing token counts affect only cost reporting.
- Try to pair a baseline response with another variant’s workspace. Expect no separate scoring entry point. Edit the workspace after recording and confirm the original verdict remains unchanged.

## Reporting

- Repeat a confirmed benchmark plan. Expect two runs. Retry a timed-out job in the second run. Expect two attempts for that job, one invalid and one completed.
- Both installations satisfy a criterion. Expect the report to show the verified installations, the matching verdicts and no observed improvement on that criterion.
- Supply only baseline results to prune-skill. Expect a recommendation where justified and no claim about skill effectiveness.

## Compare Git revisions

Use [comparison](compare.py) from a host Python driver. Supply variant labels and Git revisions in order. Use `"baseline": None` for an unaided comparison. Pass a [static validator](../../plugins/adapt-skill/references/static-validation.md) and a human review callback that accepts the attempt identity. Keep machine settings in the caller.

```python
from compare import comparison
from benchmark_archive import fresh, history
from benchmark_budget import Budget

pairs = (("gpt-6.2-sol", "low"), ("gpt-6.3-astra", "low"))
with comparison({"before": "HEAD^", "after": "HEAD"}, ["replay-plan"], pairs,
                repetitions={"replay-plan": 2}, budget=Budget(8, 900),
                validate=review_sources, manual=review_answer,
                environments=machine_settings) as (plan, prepared):
    offers = history(prepared)
    # Call only after configuration confirmation and separate fresh launch approval.
    attempts = fresh(plan, prepared)
```

For approved agent grading, pass `evaluator="agent"`, `judge_model`, `judge_effort` and the `judge` callback to `comparison`. For other suites, supply a case freezer like [planning.freeze_case](planning.py). Freeze the judge settings with each agent rubric. Pass control fixtures in `controls`.

The driver resolves each revision to a commit and stages the plugin and run on native temporary storage. It includes preparation time in the budget. On exit it checks the evidence copy under `runs/` before writing any completion marker. If publication fails, the error gives the path to the retained native run. Follow the [runner](../../plugins/adapt-skill/skills/benchmark-skill/references/runner.md) for reuse, concurrency and interruption handling.

## Historical studies

- [Regression gates](studies/20261231-regression-gates.md)
- [Connectivity smoke](studies/20261231-connectivity.md)
