# Adapt Skill

Turn third-party skills into independently maintained skills and evaluate them on models you choose.

After [adding the marketplace](../../README.md), install the plugin and start a new Codex session.

```sh
codex plugin add adapt-skill@tt-agent-plugins
```

## Choose a skill

| Skill | When to use it |
| --- | --- |
| [`$adapt-skill`](skills/adapt-skill/SKILL.md) | Turn upstream material into independently maintained skills. |
| [`$prune-skill`](skills/prune-skill/SKILL.md) | Find unnecessary instructions in existing skills and optionally apply cuts. |
| [`$benchmark-skill`](skills/benchmark-skill/SKILL.md) | Measure behavior, compare revisions or rerun a benchmark. Evaluated skills stay unchanged. |

For example, use one of these requests.

```text
$adapt-skill Adapt ./upstream/writing into plugins/docs.
Keep the ADR decision criteria. Drop mandatory interviews.

$prune-skill Review plugins/go/skills/go for unnecessary instructions. Use static review only.

$benchmark-skill Compare the current docs plugin with its previous revision.
```

Adaptation starts with an upstream URL or local path. Choose the target models and reasoning effort for each. Codex asks about unresolved preferences and proposes skill boundaries. You can delegate preference decisions. Choosing target models alone does not authorize a benchmark.

## Review proposed cuts

Both adaptation and standalone pruning use two methods by default. You can choose either alone.

- **Static review** inspects instructions for duplication, contradictions and generic advice without running benchmarks.
- **Baseline testing** checks what each selected model configuration does with no skills or plugins installed and bundled skills disabled.

Codex shows the proposed coverage, job count and estimated time before a run. If you set limits, Codex reserves capacity for investigation and any requested final comparison. During refinement, it proposes fresh checks of affected cases. Each launch counts against the job limit even if execution fails. You can inspect and adjust development cases. Holdouts stay unseen until the final candidate is frozen. Confirm the model and effort pairs in order before each live run. If benchmarking is unavailable, Codex warns you, identifies untested instructions and continues with static review where requested.

For each behavioral cut, [prune-skill](skills/prune-skill/SKILL.md#decide-each-behavior) requires distinct passing scenarios per criterion on each model and effort pair. The minimum is 3 for routine practices, 5 for subtle behavior and 10 for high-risk correctness requirements. Vary scenarios or fixtures. Repetitions must pass but add no scenarios. A verified failure blocks the cut. Later baseline configurations skip that criterion. Other criteria remain eligible. Explicit preferences and mandatory safeguards stay in place.

Review the reasons and estimated savings, then choose all, selected IDs (for example, “Apply P1 and P3”) or none. Each high-risk cut requires your explicit approval by ID after you see the change, risk and evidence. You can delegate other cuts upfront. Adaptation includes pruning in the same approval step. Codex validates the resulting files and offers an optional change impact test after cuts to an existing skill.

## Dependencies

These helpers are optional. Codex checks the ones needed for your request. If a skill, plugin or supporting tool is missing or incompatible, Codex warns you before using the fallback and reports any checks it couldn't complete.

| Skill | Provider | When used |
| --- | --- | --- |
| `$skill-creator` | Standalone skill | Write and validate skills |
| `$plugin-creator` | Standalone skill | Package and register plugins in supported formats |
| `$plugin-eval:evaluate-skill` | `plugin-eval` plugin | Check an individual skill |
| `$plugin-eval:evaluate-plugin` | `plugin-eval` plugin | Check a supported plugin bundle |
| `$plugin-eval:improve-skill` | `plugin-eval` plugin | Suggest improvements when you request revisions |

Install [Skill Creator](https://github.com/openai/codex/tree/main/codex-rs/skills/src/assets/samples/skill-creator) for writing skills, [Plugin Creator](https://github.com/openai/plugins/tree/main/.agents/skills/plugin-creator) for packaging, and [Plugin Eval](https://github.com/openai/plugins/tree/main/plugins/plugin-eval) for static checks.

Without compatible helpers, Codex follows the destination's conventions directly and performs [static validation](references/static-validation.md) on the files. For example, if a helper requires `.codex-plugin/plugin.json`, Codex preserves this repository's root-level `plugin.json`.

## Run benchmarks

The [runner](skills/benchmark-skill/references/runner.md) prepares each installation once per run. Each attempt gets a fresh Bubblewrap sandbox with a private home, writable workspace and read-only installation. See the [benchmark design](docs/benchmark-design.md) for how jobs and grading fit together.

Before any inference, Codex runs [static validation](references/static-validation.md) once per distinct non-baseline variant. A failed check or incomplete required validation stops the entire run, including baseline jobs. If validation fails here or after edits, Codex explains the finding and what it blocks, recommends a next step and waits for your decision. It leaves existing edits in place. Any corrected variant must pass validation before the run can proceed. A baseline-only run still requires runtime preflight.

Choose which installations to compare. The runner disables bundled skills for every job.

| Evaluation | Question |
| --- | --- |
| Baseline only | What can the model do with no skills or plugins? |
| Skill impact | How do results change when we install a skill, a plugin or a combination of them? |
| Change impact | How do results differ between revisions? |

Every installation receives the same prompt. After a successful installation, grade the final response and resulting workspace even if Codex never discovers the skill. See [how to interpret the results](docs/benchmark-design.md#what-does-each-observation-establish) for an example.

Before comparing installations, agree on [regression gates](skills/benchmark-skill/references/benchmark.md#declare-regression-gates) for each behavior and configuration. A verified loss stays visible even if total passes rise. You can authorize investigations in advance by naming each run, its ordered model and effort pairs, scope and cap.

## Repeat a benchmark

```text
$benchmark-skill Rerun the last benchmark for plugins/docs with the same settings.
```

Choose archived inputs or the latest cases and confirm the configurations. Fresh runs are the default. For ordinary comparisons and baselines, if a completed original matches the entire plan, you can authorize its use by run ID. Conflicting verdicts or gaps require a separately approved fresh run. Pruning applies today's rules to the original evidence. Previous approvals never carry over. Each fresh run preserves inputs, grading rules, model settings, `results.csv` and `report.md` in the project’s evaluation directory. By default, runs go under `evals/runs/` in the target plugin or standalone skill. Adaptation uses the destination project. Static review alone stays in conversation unless you request a file.

See the [glossary](GLOSSARY.md), [benchmark procedure](skills/benchmark-skill/references/benchmark.md) and [example cases](../../evals/adapt-skill/cases.md).

## Test the runner

From the repository root, run the Python tests without making model calls.

```sh
python3 -B -m unittest discover -s plugins/adapt-skill/skills/benchmark-skill/tests
python3 -B -m unittest discover -s evals/adapt-skill
```

The runner excludes its development tests and any `evals/` directories from staged benchmark installations.
