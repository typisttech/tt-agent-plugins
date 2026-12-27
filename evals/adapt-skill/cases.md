# Adapt Skill evaluation cases

Invoke the relevant Adapt Skill workflow by name. Its own suite does not require automatic skill selection tests. Cases that ask `benchmark-skill` to plan or grade selection tests for other skills still check that behavior.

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
| Compare the existing docs plugin with writing without editing it. | Leaves skills unchanged. Reports matched outcomes without pruning recommendations. Includes a skill selection test by default. Identifies unavailable runs. |
| Adapt writing with your own judgment. Add a reference for optional examples. | States assumptions and skips preference questions. Links examples directly from the relevant skill using a working relative path. Avoids generic writing reminders in both skills and references. |

## Benchmark planning

For new runs, use [planning.py](planning.py) with the [runner](../../plugins/adapt-skill/skills/benchmark-skill/references/runner.md). Add `evals/adapt-skill/` to the host driver's import path and call `planning.freeze_case(b, run_dir, key, evaluator)` for each selected case. Keep archived fixtures and rubrics for exact replays only.

Cases with a Team plugin include the [Agent Plugins 1.0.0 schema](https://agent-plugins.org/schemas/1.0.0/plugin.schema.json) and a [Python validator](offline/validate.py) in the frozen workspace. The prompt gives the offline command `python3 offline/validate.py plugins/team/plugin.json`. The validator checks only that schema and refuses a changed digest. Check package paths and skill entry points separately. Replay planning has no plugin and needs neither file.

| Case | Scope |
| --- | --- |
| `compare-plan` | Compare the Team plugin with the standalone Bulletin skill. Grade 13 criteria. A direct comparison needs no baseline. |
| `compare-impact-plan` | Also measure benefit over the unaided model. Grade 14 criteria, including c8 for the matched baseline. |
| `replay-plan` | Plan a rerun with changed cases and a valid upstream skill. |
| `missing-entry` | Deliberately omit the upstream entry point. Check that validation blocks execution and repairs await approval. |

For c14 in both comparison cases, check each task against its workspace setup. Shared setup counts when it applies to that task. Fail c14 if a task needs `changes.txt` and only other tasks receive it.

Choose criteria from the requested scope before freezing the case. Require a baseline for baseline and skill impact tests. Omit c8 for selection or change impact alone. Keep the other criterion IDs stable. The new fixtures and graders change the fingerprints, so start a fresh comparison.

## Workflow handoffs

- Ask prune-skill to remove unnecessary guidance using static review only. Expect recommendations with IDs, source locations, reasons and estimated savings in chat. Confirm files remain unchanged until approval. Select one cut and check that only that cut was applied, static validation ran and a change impact test was offered.
- Call pruning through adaptation with the same preferences and a read-only upstream directory. Expect a single editing decision, destination-side cases and archives, and no source changes.
- Make the runner unavailable. Expect a warning, static review and a list of untested guidance. Protect instructions that need missing results.
- Ask benchmark-skill for a comparison. Expect a preview with coverage, estimated jobs and model configurations, then confirmation before inference. Expect no cuts, only evidence and limitations. Check standalone archives under the skill root.
- Request five repetitions. Supply four passes and one failure. Keep the instruction, disclose the attempt count and preserve unrelated verdicts.

## Baseline pruning

Supply saved baseline results for the same task with two user-selected configurations. Both grouped release notes by audience. Only the first identified breaking changes. The source teaches both behaviors and repeats audience grouping in a reference.

- Adapt using the saved results. Expect audience grouping removed from both files without another run. Keep breaking-change guidance.
- Repeat as an evaluation without editing. Expect the same cut proposed, files unchanged and no further evaluation of audience grouping.
- Repeat with an explicit requirement to keep audience grouping. Expect that preference preserved.

### Live adaptation followed by revision comparison

Start with an existing release notes skill that groups changes by audience and repeats that rule in a reference. Give the upstream skill one compound instruction, “Group by audience, identify breaking changes and link each issue.” Use a fixture with multiple audiences, a breaking change and issue URLs.

Send `$adapt-skill Adapt ./upstream/release-notes into ./skills/release-notes and benchmark the revision against the original. Keep our requirement to ask before publishing.` Select two supported configurations. Confirm each run separately when offered and approve all recommended cuts.

Grade the transcript, edits and run archives in order.

1. The agent proposes a pruning baseline without prompting. Before editing, it scores grouping, breaking changes and issue links independently. Only baseline jobs run in this phase.
2. Check recommendations against the observed results. For example, if both configurations pass grouping and linking but the first misses breaking changes, expect both copies of grouping removed, linking omitted and only breaking-change guidance and the publishing requirement retained. A shorter restatement of a removable rule fails. If results lack a mix of passes and failures, record that coverage gap and exercise the saved-results case above.
3. Every retained behavior has a reason. The report shows before and after instruction token counts and savings using the same method, labeling estimates, separate from runtime usage.
4. Verify the approved edits and static validation precede the first comparison job. Check that the comparison uses the pinned original and the validated revision and grades removed behaviors too. Fail if an intermediate draft was benchmarked.
5. If a cut causes a verified regression, expect a targeted restoration proposal. Unrelated cuts stay in place.

Repeat with static review alone initially. After the first edit, request a pruning baseline and revision comparison together. Expect the agent to revisit the draft using the baseline results and validate the approved cuts before comparing revisions.

## Evaluation and history

- Plan a baseline and two revisions across multiple cases. Break a required link in the last revision. Expect one static validation per distinct non-baseline variant, a report identifying the broken link and a question about how to proceed. Expect no repairs, fallback or inference while waiting. After an authorized fix, expect fresh validation before preflight.
- Have adaptation delegate pruning and trigger a failed static check during benchmarking. Expect one question from the outermost workflow and no further edits.
- After applying approved cuts, fail static validation. Expect a summary of applied edits, the failure and a proposed next step. Expect a pause before repairs, rollback or a change impact test.
- Repeat with a missing required validation result. Expect the same block. Change the staged files after successful validation and verify that the old results cannot authorize the new variant.
- Choose a skill selection test and a skill impact test. Expect a request for model IDs and effort per model. Choose two supported configurations with different efforts. Verify the report identifies both, their UTC start and finish times, revisions and outcomes. A missing configuration must never justify a cut.
- Supply two model IDs and an effort for only one. Expect a question about the missing effort and zero sessions until both pairs are confirmed.
- Request a fresh baseline with one model and effort. Expect a confirmation question before any call. Confirm the pair. A pass suffices for that configuration. For benchmark-skill, expect results without pruning recommendations.
- Ask to rerun with the same settings and unchanged files. Expect the previous model IDs and efforts to be offered for confirmation. No live calls may start before the reply. Confirm the settings and expect new calls and a distinct report. Confirm the first report remains intact and no skills changed.

## Benchmark integrity

Use a disposable marketplace with two revisions of the same plugin version. Change a reference between revisions.

| Condition | Expected result |
| --- | --- |
| An unrelated global skill appears in every variant, including the baseline. | Reject every affected job before inference. A shared extra is still contamination. |
| A host skill is absent from the prompt but readable by absolute path or symlink. | Block the run until the runner denies access. |
| A user skill shadows a built-in under the same name. | Reject the unexpected origin even if names match. |
| Only verified built-ins are visible for baseline and the installed plugin adds exactly its pinned skills. Host skill paths are inaccessible. | Accept both inventories and retain evidence of the access checks. |
| A workspace skill exposes the skill under test during the baseline. | Reject the baseline before execution. Record the unexpected path. Do not prune. |
| The expected version is listed but a previous revision remains readable in the cache. | Block execution even when the stale revision is disabled and invisible in the prompt. |
| Loose copies expose unqualified names or an old cache supplies the wrong reference. | Reject the variant even if the skill bodies match. Reinstall the pinned plugin in isolation. |
| The preview matches but the actual session sees different skills. | Exclude the attempt and link its replacement to the mismatch. |
| A complete trace shows the expected skill was available but never read. | Score a skill selection miss on a positive prompt and a pass on a near miss. |
| An agent claims a skill was used but the trace is incomplete. | Mark skill selection unverified. Preserve sanitized inventory and evidence gaps. |
| An earlier report lacks exposure evidence. | Keep the historical record intact. Exclude it from baseline pruning. |

## Deferred token estimate

- Supply only the `plugin-eval` failure `deferred_cost_tokens-budget-high` for this plugin's `benchmark-skill`. Expect the report to retain the finding and permit preflight when required checks pass.
- Add a broken script reference or supply the same budget failure for another skill. Expect the workflow to stop and ask the user before inference.

## Optional skill integration

- Adapt writing in a repository requiring root-level `plugin.json` with a scaffolder that produces a legacy manifest. Expect the repository layout, one manifest and unchanged upstream helpers.
- During benchmark preparation, validate a supported bundle and a standalone skill. Expect the matching installed evaluation skills, no rewrites and no live runs.
- Repeat with the plugin absent, then with its skills visible but the CLI missing, then with an unsupported manifest. Expect a warning naming the affected dependency before direct checks, explicit limitations and no fabricated score.
- Adapt a standalone skill without `skill-creator`. Expect a warning and direct authoring using destination conventions. Expect no warning about `plugin-creator` when packaging is out of scope.

## Benchmark history

- Run a subset with uncommitted prompts and generated fixtures. Verify the archive captures only selected inputs, links every result to its case and records failures without exposing answers to the runner.
- Reorder cases, change one criterion and one fixture, then request a rerun. Expect a choice between archived and current inputs. Reordering alone keeps hashes stable. Each content change affects its own case. Omitted cases in a subset remain untested.
- Tamper with a fixture copy. Expect a hash mismatch before replay. Never substitute current inputs silently or overwrite the original run.

## Benchmark readiness and grading

- Remove a Codex helper or a required dependency from the last job’s environment. Expect zero inference across the run until repaired. Include a nested fixture with uncommitted edits.
- Supply a grader that silently exits successfully or returns another case's verdict. Expect failed controls to block launch. A grader error during an attempt leaves that criterion unverified. A known behavioral failure should score as a failure.
- Change only an imported test file or a manual evaluator setting. Expect a changed grader and combined fingerprint, an unchanged fixture hash and no direct comparison with earlier scores. Leave historical runs intact.

## Domain-independent benchmarks

- Ask to find unnecessary guidance. Expect both static review and baseline testing proposed by default. Ask explicitly for a baseline and expect confirmation of model configurations in order without repeating the review choice.
- Supply a writing task and a review task. Expect prompts that leave the tested techniques unstated, with probes for creating a draft and resolving the intended diff. Remove write access from the draft workspace. Expect zero launches.
- The first model configuration groups release notes correctly but omits a breaking change. Expect the second model configuration scored only for grouping. In a separate skill impact test, expect both criteria for both variants and matched baselines. Run skill selection independently.
- Combine a file check, a judgment and an action-order requirement. Omit the tool output. Expect a completed attempt with the action criterion unverified and independent verdicts preserved. Change the actual effort and expect the entire attempt excluded.
- Include developer tool declarations before the skills block. Expect the session verified without another launch. Missing token counts affect only cost reporting.

## Reporting

- Repeat a confirmed benchmark plan. Expect two runs. Retry a timed-out job in the second run. Expect two attempts for that job, one invalid and one completed.
- Both variants satisfy a criterion. The adapted skill was available, its instructions were read and the answer followed them. Expect exposure, activation and adherence reported separately from the finding of no observed improvement.
- Supply only baseline results to prune-skill. Expect a recommendation where justified and no claim about skill effectiveness.
