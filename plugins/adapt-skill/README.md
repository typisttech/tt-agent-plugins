# Adapt Skill

Turn third-party skills into independently maintained skills and evaluate them on models you choose.

After [adding the marketplace](../../README.md), install the plugin and start a new Codex session.

```sh
codex plugin add adapt-skill@tt-agent-plugins
```

Start with an upstream URL or local path. First choose the target models and reasoning effort for each, either in your request or when Codex asks. Codex then interviews you about preferences and proposes skill boundaries. Say “use your judgment” to delegate preference decisions.

Codex keeps guidance that any target may need, even if you skip benchmarking. Choosing targets does not authorize live runs.

```text
$adapt-skill Adapt ./upstream/writing into plugins/docs.
Keep the ADR decision criteria. Drop mandatory interviews.
```

## Choose checks in conversation

After adaptation, or whenever you give it an existing plugin, Codex lists available checks and asks which to run. For example,

```text
$adapt-skill plugins/docs
```

Choose static validation, a no-skill baseline, skill discovery, behavioral comparison, regression testing, any combination or none. Before every live benchmark, Codex asks you to select or confirm the models and reasoning effort for each, including on reruns. Evaluation alone leaves skills unchanged.

When adapting, Codex removes guidance that every selected configuration passes without skills. It skips further tests for that behavior and keeps explicit preferences and safeguards.

## Optional skills

Codex consults `$skill-creator` for skill authoring and `$plugin-creator` for packaging. Static checks use `$plugin-eval:evaluate-skill` or `$plugin-eval:evaluate-plugin` when available. Requested revisions can use `$plugin-eval:improve-skill`. The destination repository determines the package format. If a helper expects a different layout, Codex follows the repository’s rules directly and reports any checks it could not perform.

## How Codex verifies a comparison

Before the first model call, Codex prepares every fixture, probes runtime helpers and dependencies, and tests executable graders against controls. A setup failure blocks the batch. An invalid check contributes no score.

Before each run, Codex checks that the benchmark instance cannot read global or workspace skills from the host. It compares every visible skill with a clean installation of the same Codex build. The baseline allows only verified built-ins. Other instances may additionally expose only the revision under test. An unexpected skill or an accessible second copy of the target blocks the run even if it never activates. File hashes catch revisions that share a version number.

Codex installs each plugin revision in an isolated profile and checks the names, paths and contents available to the model. The report distinguishes a missing installation from a skill the model saw but skipped. Invalid runs cannot affect scores or justify removing guidance.

## Repeat a benchmark

```text
$adapt-skill Rerun the last benchmark for plugins/docs with the same settings.
```

Choose the original archived cases or the latest suite. Each benchmark creates a new directory in the target’s `evals/runs/` with a report, session results, environment details, tested cases and starting fixtures. Editing the current suite leaves earlier runs intact.

Stable IDs link cases across revisions. Content hashes detect changes to prompts, expected activation, grading criteria, fixtures and graders. New runs preserve executable checks and their dependencies or the rubric and evaluator settings for manual review. Older runs remain available for reference. Unchanged sources still get fresh runs. Ask explicitly to reuse previous observations.

See the [evaluation procedure](skills/adapt-skill/references/benchmark.md) and [example cases](evals/cases.md).
