# Benchmark design

The [runner](../skills/benchmark-skill/references/runner.md) handles preflight, scheduling, session verification and grading. The agent supplies domain-specific tasks, probes and judgments. The [architecture decision](adr/0001-domain-independent-benchmarks.md) explains this boundary. See the [glossary](../GLOSSARY.md) for the vocabulary.

## What counts as one measurement?

A benchmark plan combines three independent choices with grading rules and a configuration order.

| Choice | Question | Example |
| --- | --- | --- |
| Model configuration | Which model and reasoning effort? | The same model at two efforts gives two configurations |
| Skill variant | Which instructions are available? | Baseline and the adapted plugin at a pinned revision |
| Benchmark case | What work is requested? | Draft release notes from a list of changes |

Two configurations, two revisions and one change impact test yield four jobs. If one job runs twice because its first attempt used the wrong revision, the run has five attempts. Only the four completed attempts contribute scores. Repeating this plan tomorrow starts a second run with its own attempts.

The clean runtime used to establish the built-in inventory is a preflight reference. A baseline job uses that inventory to answer a real prompt. Grader controls test the grader without a model call.

## What does each observation establish?

Consider a skill that asks writers to group release notes by audience. The evaluation uses the same task, source notes, model configuration and grader for both variants. Only the adapted variant prefixes the task with `$team:bulletin`. The name requests the skill. A verified read or injection establishes activation.

| Question | Evidence | Finding |
| --- | --- | --- |
| Exposure | The pinned skill is visible and readable | The model could access it |
| Activation | The trace confirms a read of the pinned instructions | The model received them |
| Adherence | The resulting draft groups changes by audience as instructed | The model followed this instruction |
| Effectiveness | Both drafts pass the grouping criterion | No improvement observed on this criterion |

A model can produce a good draft without activating the skill. That supports a behavioral pass, but leaves adherence unverified. A baseline alone can identify a pruning candidate. Measuring effectiveness requires a matched comparison.

## How does a result affect pruning?

Suppose one release-note case tests two pruning candidates. Each has one criterion. Two model configurations run in the confirmed order.

| Criterion | First configuration | Second configuration | Decision |
| --- | --- | --- | --- |
| Group changes by audience | Pass | Pass | Eligible to prune |
| Disclose breaking changes | Fail | Skipped | Keep the instruction |

The second job still runs because grouping remains undecided. If both criteria had failed on the first configuration, the second job would have no attempt. Only disclosure remains undecided for pruning. A skill impact test compares both criteria against a matched baseline. Change impact tests run independently.

## Which evidence is missing?

| Observation | Consequence |
| --- | --- |
| The session used a different model or saw an unexpected skill | Invalidate the attempt and exclude all its scores |
| The complete trace shows no delivery of the named skill | Record failed activation and grade task outcomes independently |
| The trace cannot establish activation | Leave activation unverified and preserve independent behavior scores |
| A grader failed to execute | Leave the affected criterion unverified |
| A verified answer missed a requirement | Fail that criterion |
| Token counts are missing | Report the cost gap and keep valid scores |

An invalid attempt leaves every active criterion unverified. A completed attempt can have a mix of verdicts. Only passes and failures contribute to comparisons. Skipping a whole job creates no attempt.

For the operational steps, see [evaluation choices and isolation](../skills/benchmark-skill/references/benchmark.md) and [case design](../skills/benchmark-skill/references/case-design.md).
