# Adapt Skill

Adapt Skill turns third-party guidance into independently maintained skills. Its benchmarks measure which instructions a model still needs for a particular workflow.

## Language

### Adaptation

**Adapted skill**:
An independently maintained skill that combines useful upstream expertise with the user's preferences. One source can yield several skills, and one skill can draw on several sources.

**Pruning candidate**:
A specific instruction or example under consideration for shortening or removal. One candidate may occur in several places.

**Static review**:
Inspection of skill content for duplication, contradictions and unnecessary requirements.

**Static validation**:
Checks of package structure, metadata, links and resource paths. Both static validation and **Static review** run without model inference on benchmark cases.

### What varies in a benchmark

**Model configuration**:
A model ID paired with a reasoning effort. Changing either creates a different configuration.
_Avoid_: Target, model alone

**Skill variant**:
The intended set of skills and exact revisions available to a model. The **Baseline**, upstream skills and an **Adapted skill** are examples.
_Avoid_: Version, environment

**Baseline**:
The **Skill variant** containing only verified runtime built-ins. It measures unaided behavior.
_Avoid_: Previous run, previous revision

**Benchmark case**:
A task with a stable identity, a prompt, a **Fixture** and at least one **Criterion**. A revision can change the task while preserving its identity.

**Fixture**:
The initial workspace and task inputs for a **Benchmark case**.

**Criterion**:
One independently assessable expectation within a **Benchmark case**. A response can satisfy one criterion and miss another.

### Execution

**Benchmark plan**:
The selection of **Benchmark cases**, **Model configurations**, **Skill variants**, grading rules and configuration order for an evaluation.

**Benchmark run**:
One execution of a **Benchmark plan**. Repeating the same plan creates a new run.

**Benchmark job**:
One planned combination of **Benchmark case**, **Model configuration** and **Skill variant** within a **Benchmark run**. A skipped job has no **Attempt**.

**Attempt**:
One execution of a **Benchmark job**. Retrying the same job creates a separate attempt, including when the first launch failed.

**Capability**:
An operation the benchmark environment must support, such as resolving a review's base revision.

**Probe**:
A preflight operation that demonstrates a **Capability** before inference.

**Sequential elimination**:
A baseline strategy that stops testing a **Criterion** on later model configurations after the first verified failure. Other criteria in the same case remain eligible.

### Skill evaluation

**Skill exposure**:
The skills an **Attempt** can discover or read, including copies absent from the prompt.

**Skill activation**:
Delivery of an exposed skill’s instructions to the model through a verified read or direct injection.

**Skill adherence**:
The extent to which the model follows an activated skill’s applicable instructions.

**Skill effectiveness**:
The difference in task outcomes between a **Skill variant** and the **Baseline** under matching conditions. The difference can show improvement, no observed change or regression.

### Grading

**Evidence**:
An observation relevant to a **Criterion**, such as an answer excerpt, a test result or a recorded action.

**Grader**:
A check or judgment rule that assesses **Evidence** against a **Criterion**.

**Grader control**:
A known input used to test a **Grader** itself, such as a broken solution that should fail.

**Attempt status**:
Whether an **Attempt** completed under verified conditions (completed) or must be excluded from scoring (invalid).

**Verdict**:
The result for one **Criterion**. Pass and fail express a judgment based on **Evidence**. Unverified means the evidence is insufficient. Skipped means the plan intentionally omitted the assessment.
