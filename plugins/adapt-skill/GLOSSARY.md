# Adapt Skill

Adapt Skill turns third-party guidance into independently maintained skills. Its benchmarks measure which instructions a model still needs for a particular workflow.

## Language

### Workflows

**Adaptation**:
Turning upstream expertise into one or more independently maintained skills. **Adaptation** includes **Pruning** by default.

**Pruning**:
Identifying guidance to remove or shorten while preserving useful expertise, user preferences and safeguards. By default, **Pruning** combines **Static review** with **Baseline testing**.

**Benchmarking**:
Measuring how **Model configurations** perform on **Benchmark cases** with one or more **Skill variants**. A benchmark can assess an existing skill or plugin independently of **Adaptation** or **Pruning**.

### Skill content

**Adapted skill**:
An independently maintained skill that combines useful upstream expertise with the user's preferences. One source can yield several skills, and one skill can draw on several sources.

**Pruning candidate**:
A specific instruction or example under consideration for shortening or removal. One candidate may occur in several places.

**Static review**:
Inspection of skill instructions for duplication, contradictions and unnecessary guidance without running benchmark cases.

**Baseline testing**:
Running **Benchmark cases** with the **Baseline** to check which instructions the selected **Model configurations** already follow.

**Static validation**:
Checks of package structure, metadata, links and resource paths. Both static validation and **Static review** run without model inference on benchmark cases.

### What varies in a benchmark

**Model configuration**:
A model ID paired with a reasoning effort. Changing either creates a different configuration.
_Avoid_: Target, model alone

**Skill variant**:
The set of skills and plugins installed for a benchmark, including their exact revisions. The empty set is the **Baseline**.
_Avoid_: Version, environment

**Baseline**:
The **Skill variant** with no installed skills or plugins and all bundled skills disabled.
_Avoid_: Previous run, previous revision

**Benchmark case**:
A task with a stable identity, a prompt, a **Fixture** and at least one **Criterion**. A revision can change the task while preserving its identity.

**Scenario**:
The situation that tests a **Criterion**. Rewording a **Benchmark case** or repeating it leaves the scenario unchanged.

**Fixture**:
The initial workspace and task inputs for a **Benchmark case**.

**Criterion**:
One independently assessable expectation within a **Benchmark case**. A response can satisfy one criterion and miss another.

### Execution

**Benchmark plan**:
The selection of **Benchmark cases**, **Model configurations**, **Skill variants**, grading rules, repetition counts and configuration order for an evaluation.

**Benchmark run**:
One execution of a **Benchmark plan**. Repeating the same plan creates a new run.

**Benchmark job**:
One planned combination of **Benchmark case**, **Model configuration**, **Skill variant** and repetition number within a **Benchmark run**. A skipped job has no **Attempt**.

**Attempt**:
One execution of a **Benchmark job**, including a failed setup. A planned repetition is a separate job.

**Launch**:
One start of model inference for a **Benchmark job** or a **Grader**, even if execution fails. An **Attempt** that fails during setup has no launch.

**Interrupted run**:
A **Benchmark run** that stopped before completion. Its verified failures can rule out a **Pruning candidate**, but its passes cannot establish coverage.

**Original archive**:
The immutable record of a completed **Benchmark run** and its own **Attempts**. Reusing the **Benchmark results** creates no new **Benchmark run**.

**Study**:
A summary of **Benchmark results**, their limitations and the evidence available for inspection. A study can outlive its **Original archive**.

**Capability**:
An operation the benchmark environment must support, such as resolving a review's base revision.

**Probe**:
A preflight operation that demonstrates a **Capability** before inference.

**Sequential elimination**:
A **Pruning** strategy that stops testing a **Criterion** on later model configurations after the first verified failure. Other criteria in the same case remain eligible.

### Skill evaluation

**Baseline-only evaluation**:
A **Benchmark run** that measures task outcomes using only the **Baseline**.

**Impact evaluation**:
A comparison of task outcomes across two or more **Skill variants** using the same prompt, **Fixture**, **Model configuration** and grading rules. It can compare an installation with the **Baseline** or compare installations directly.

**Task outcome**:
The observable result of an **Attempt**, such as the final answer, files produced or resulting workspace state.

### Grading

**Benchmark results**:
The recorded outcomes of a **Benchmark run**, including **Verdicts** and supporting **Evidence**.

**Evidence**:
An observation about a **Task outcome** relevant to a **Criterion**, such as an answer excerpt, a file difference or a test result.

**Grader**:
A check or judgment rule that assesses **Evidence** against a **Criterion**.

**Grader control**:
A known input used to test a **Grader** itself, such as a broken solution that should fail.

**Attempt status**:
Whether an **Attempt** completed under verified conditions (completed) or must be excluded from scoring (invalid).

**Verdict**:
The result for one **Criterion**. Pass and fail express a judgment based on **Evidence**. Unverified means the evidence is insufficient. Skipped means the plan intentionally omitted the assessment.

**Holdout**:
A distinct **Benchmark case** reserved before refinement and kept hidden from the refiner until the final candidate is fixed. Exposure ends its eligibility for future use as a holdout.

**Regression gate**:
A rule agreed before comparison for judging one behavior on one **Model configuration** across two **Skill variants**. It identifies the required criteria, coverage and consequences of a loss.
