# Adapt Skill

Turn third-party skills into independently maintained skills and evaluate them on models you choose.

After [adding the marketplace](../../README.md), install the plugin and start a new Codex session.

```sh
codex plugin add adapt-skill@tt-agent-plugins
```

Start with an upstream URL or local path. First choose your model configurations (model ID and reasoning effort), either in your request or when Codex asks. Codex then interviews you about preferences and proposes skill boundaries. Say “use your judgment” to delegate preference decisions.

Codex keeps guidance that any selected model configuration may need, even if you skip benchmarking. Choosing model configurations does not authorize live runs.

```text
$adapt-skill Adapt ./upstream/writing into plugins/docs.
Keep the ADR decision criteria. Drop mandatory interviews.
```

## Choose checks in conversation

Live benchmarks require a recent Codex CLI that lists skills by name and file path without descriptions. See [why discovery depends on the inventory format](docs/adr/0002-names-only-skill-discovery.md).

After adaptation, or whenever you give it an existing plugin, Codex lists available checks and asks which to run. For example,

```text
$adapt-skill plugins/docs
```

Choose static validation, a baseline with only runtime built-ins, skill discovery, behavioral comparison, regression testing, any combination or none. Before every live benchmark, Codex asks you to select or confirm the models and reasoning effort for each, including on reruns. Evaluation alone leaves skills unchanged.

For pruning, choose static review, baseline benchmarking or both. Confirm the order of your model configurations. After the first baseline failure, Codex skips that criterion on later configurations. Upstream comparisons include discovery by default.

When adapting, Codex removes guidance that all selected model configurations demonstrate on the baseline. It skips further tests for that behavior and keeps explicit preferences and safeguards.

## Read the results

The report distinguishes which skills were available, which instructions the model received, whether it followed them and whether the outcome improved over the baseline. See the [worked comparison](docs/benchmark-design.md#what-does-each-observation-establish) for an example.

Codex checks for unrelated skills and stale revisions before inference. An invalid attempt cannot justify a cut. A completed attempt can still have an unverified criterion if evidence is missing.

## Repeat a benchmark

```text
$adapt-skill Rerun the last benchmark for plugins/docs with the same settings.
```

Choose the archived cases or the latest suite. Repeating a benchmark plan creates a new run under the evaluated plugin’s `evals/runs/`. Each run preserves the inputs, grading rules, model settings, results and report. Earlier runs remain available for reference.

See the [glossary](GLOSSARY.md), [evaluation procedure](skills/adapt-skill/references/benchmark.md) and [example cases](evals/cases.md).
