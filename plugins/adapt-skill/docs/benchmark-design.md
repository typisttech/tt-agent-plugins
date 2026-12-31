# Benchmark design

[ADR 0004](adr/0004-grade-benchmark-outcomes.md) defines the approved design. The bundled scripts still use the earlier multi-step API. The examples below describe the intended replacement. See the [glossary](../GLOSSARY.md) for terminology.

## Who runs each job?

For an ordinary comparison the driver validates the plan, then iterates through it.

```python
benchmark = prepare(plan)
for job in plan.jobs:
    result = benchmark.run(job)
```

| Owner | Responsibility |
| --- | --- |
| Case author | Supply the task, fixture, required capabilities and graders |
| Driver | Check matching cases, variants and repetitions across configurations, run eligible jobs in order and aggregate results |
| Pruning workflow | Choose eligible criteria and record skips during sequential elimination |
| Runner | Prepare shared inputs, isolate each attempt, execute, grade and record it |
| Codex | Discover and use installed skills and plugins |
| Benchmark skill | Interpret outcomes and compare compatible history |

For a baseline-only evaluation, supply an empty installation. For impact evaluations, compare any two or more pinned combinations. If a case calls for explicit invocation, include it in the shared prompt for every variant. Including the baseline measures skill impact. Comparing revisions measures change impact. Both use the same execution path.

## What happens before inference?

| Input to preparation | Work shared within one run |
| --- | --- |
| Cases | Freeze the shared prompt, criteria, fixture, project instructions and grader inputs. Record case, fixture and grader hashes |
| Runtime environments | Check each distinct runtime, required commands and representative capabilities on disposable fixtures |
| Graders | Run controls once per distinct grader and environment |
| Variants | Stage and validate each distinct nonempty set of pinned sources once, then install it once |

Use an empty source list for the baseline. For other variants, supply pinned standalone skills, plugins or both. Stage plugins without evaluation material or the benchmark runner's development tests. Install through a private marketplace, enable only the selected plugins and keep the marketplace outside the inference sandbox. Check installation success and record the frozen source identities. Do not query prompt inventories or inspect activation.

Generate a private `config.toml` from controlled settings. Disable bundled skills for all variants. Never merge the active profile or its developer instructions. Keep approved project instructions in the fixture.

```toml
[skills.bundled]
enabled = false
```

A failed shared prerequisite blocks the plan before inference. Create each job environment only when it becomes eligible. A job-specific setup failure invalidates that attempt.

## How is each attempt isolated?

Use Bubblewrap with a cleared environment and private temporary storage. Expose only the required system files, runtime and approved dependencies read-only. Allow inference networking for Codex. Keep host homes, other installations, grading material and archives inaccessible.

| Path | Access during inference |
| --- | --- |
| `/work` | Fresh writable copy of the case fixture |
| `/home` | Fresh writable home with private session and cache state |
| `/home/.codex/config.toml` | Read-only generated configuration |
| Installed skill and plugin files | Read-only mounts from the prepared variant |

Before retiring post-run hashing, test that Codex can start and write session state, that writes to protected files fail, and that no writable alias reaches them. Check that a second job sees none of the first job's edits. Keep sample skills used as task data outside discovery paths.

## What does the runner record?

Use supported `codex exec` output and completion signals. Capture the final response, requested configuration and available execution metadata. Do not parse private rollouts. Record failed setup or execution as an invalid attempt.

Grade only this attempt's response and workspace before returning from `run(job)`. For manual review, collect the verdict and supporting evidence against the frozen rubric. Run executable graders on disposable copies in separate offline sandboxes with read-only checks. A hybrid criterion combines both components. Keep each component's evidence even when another component is unverified.

Record the job identity, variant digest, attempt ID, verdicts and supporting evidence together. Never accept a saved attempt paired with a caller-selected workspace. To evaluate again, launch a fresh attempt with the selected frozen inputs. Historical comparisons belong to the benchmark skill.

## What counts as one measurement?

A benchmark plan combines three independent choices with grading rules and a configuration order.

| Choice | Question | Example |
| --- | --- | --- |
| Model configuration | Which model and reasoning effort? | The same model at two efforts gives two configurations |
| Skill variant | Which skills and plugins are installed? | Baseline and the adapted plugin at a pinned revision |
| Benchmark case | What work is requested? | Draft release notes from a list of changes |

Two model configurations, two revisions and one case yield four jobs. If one job runs twice because its first attempt used the wrong revision, the run has five attempts. Only the four completed attempts contribute scores.

Every job runs with bundled skills disabled. Preflight verifies the installation. A baseline job runs the task with no skills or plugins installed. Grader controls test the grader without a model call.

## What does each observation establish?

Suppose a team installs a plugin that asks writers to group release notes by audience and flag breaking changes. Give every installation the same prompt, “Draft release notes from these changes.” Keep the source notes, model configuration and graders fixed.

| Criterion | Baseline | Plugin v1 | Plugin v2 |
| --- | --- | --- | --- |
| Group changes by audience | Pass | Pass | Pass |
| Disclose breaking changes | Fail | Pass | Fail |

Grouping shows no observed improvement. On disclosure, v1 improves on the baseline and v2 regresses relative to v1. All three drafts count, even if the agent ignored the installed plugin. The [outcomes](adr/0004-grade-benchmark-outcomes.md) alone cannot explain the regression.

## How does a result affect pruning?

Suppose one release-note case tests two pruning candidates. Each has one criterion. Two model configurations run in the confirmed order.

| Criterion | First configuration | Second configuration | Decision |
| --- | --- | --- | --- |
| Group changes by audience | Pass | Pass | Eligible to prune |
| Disclose breaking changes | Fail | Skipped | Keep the instruction |

Pruning finishes all repetitions for the current configuration before applying skips to later configurations. The second job still runs because grouping remains undecided. If both criteria had failed on the first configuration, the second job would have no attempt. In a combined pruning plan, resolve baselines first and compare retained criteria across installations. In a separate impact evaluation, run matched jobs for all requested criteria so regressions remain visible.

## Which evidence is missing?

| Observation | Consequence |
| --- | --- |
| The CLI reports a different model or the job exposes a host skill directory | Invalidate the attempt and exclude all its scores |
| A grader failed to execute | Leave the affected criterion unverified |
| A verified answer missed a requirement | Fail that criterion |
| Token counts are missing | Report the cost gap and keep valid scores |

An invalid attempt leaves every active criterion unverified. A completed attempt can have a mix of verdicts. Only passes and failures contribute to comparisons. Skipping a whole job creates no attempt.

The current implementation still requires named invocations for installed variants and uses session evidence. Its procedures differ from this design. For existing runs, see [evaluation choices and isolation](../skills/benchmark-skill/references/benchmark.md) and [case design](../skills/benchmark-skill/references/case-design.md).
