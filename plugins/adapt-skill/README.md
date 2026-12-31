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
- **Baseline testing** checks what each selected model configuration does with only verified Codex built-in skills available.

Codex shows the proposed coverage and job count before a run. You can inspect the cases and adjust them. Confirm the model and effort pairs in order before each live run. If benchmarking is unavailable, Codex warns you, identifies untested instructions and continues with static review where requested.

For each behavioral cut, every criterion must pass on every selected configuration. One verified pass per configuration suffices unless you request repetitions, in which case all must pass. After a verified failure, later configurations skip that criterion during pruning. Other criteria remain eligible. Explicit preferences and mandatory safeguards stay in place.

Review the reasons and estimated savings, then choose all, selected IDs (for example, “Apply P1 and P3”) or none. You can explicitly delegate this decision upfront. Adaptation includes pruning in the same approval step. Codex validates the resulting files and offers an optional change impact test after cuts to an existing skill.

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

The [runner](skills/benchmark-skill/references/runner.md) requires an isolated environment and a Codex CLI that exposes the [skill inventory](docs/adr/0002-names-only-skill-discovery.md) with or without descriptions. The bundled backend uses Linux, bubblewrap, Git, Python 3.11+ and standalone Codex with its command helpers. If isolation or required capabilities cannot be verified, the run stops before inference. Static checks remain available.

Before any inference, Codex runs [static validation](references/static-validation.md) once per distinct non-baseline variant. A failed check or incomplete required validation stops the entire run, including baseline jobs. If validation fails here or after edits, Codex explains the finding and what it blocks, recommends a next step and waits for your decision. It leaves existing edits in place. Any corrected variant must pass validation before the run can proceed. A baseline-only run still requires runtime preflight.

Choose one or more tests.

| Test | Question |
| --- | --- |
| Baseline test | What can the model already do? |
| Skill impact test | What changes when you invoke a skill? |
| Change impact test | What changes between revisions? |

Codex CLI lists skills by name and path. For both impact tests, the runner invokes the skill by name in each skill variant. The baseline receives the same task without the invocation. The session trace shows whether the model received the instructions.

The [report](docs/benchmark-design.md#what-does-each-observation-establish) distinguishes exposure, activation, adherence and effectiveness. It compares compatible historical results and identifies missing evidence. Runtime usage and estimated instruction savings are separate measurements.

## Repeat a benchmark

```text
$benchmark-skill Rerun the last benchmark for plugins/docs with the same settings.
```

Choose archived inputs or the latest cases and confirm the configurations. Runs use fresh attempts unless you explicitly request reuse of verified matching results. Each run preserves inputs, grading rules, model settings, results and a report in the project’s evaluation directory. By default, runs go under `evals/runs/` in the target plugin or standalone skill. Adaptation uses the destination project. Static review alone stays in conversation unless you request a file.

See the [glossary](GLOSSARY.md), [benchmark procedure](skills/benchmark-skill/references/benchmark.md) and [example cases](../../evals/adapt-skill/cases.md).

## Test the runner

From the repository root, run the Python tests without making model calls.

```sh
python3 -B plugins/adapt-skill/skills/benchmark-skill/tests/test_benchmark.py
python3 -B evals/adapt-skill/test_planning.py
```

The runner excludes its development tests and any `evals/` directories from staged benchmark installations.
