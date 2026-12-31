# Benchmark runner

Use [benchmark.py](../scripts/benchmark.py) from a temporary host-side Python driver. Keep the driver, answers and run directory outside each job’s environment. The user chooses checks and confirms model/effort pairs conversationally. Only call `batch` or `launch` after confirmation and preflight of all jobs.

The bundled backend targets Linux with bubblewrap, Git, Python 3.11+, a merged `/usr` and standalone Codex with sibling command helpers. For other platforms, use an equivalent isolated backend and preserve the [same checks](benchmark.md). Report blockers if isolation or readiness cannot be established.

## Freeze the measurement

Reserve a fresh run directory. Use a JSON fixture with UTF-8 `files`, optional `working_tree_changes` (null deletes a file) and optional integer `modes`, all keyed by relative path. Put setup inputs and seeds in the fixture. Materialize unsupported formats separately without dropping data.

When the task reviews a sample skill, list its exact `SKILL.md` path in the fixture's `skill_inputs` array. Keep samples outside discovery directories and separate from the evaluated skills. Preflight records their hashes and rejects undeclared entry points or samples in the prompt inventory.

Import the module with the skill's scripts directory on Python's import path. Substitute reviewed inputs in these examples.

```python
import benchmark as b

cases = {}
cases[key] = b.freeze(run_dir, key, prompt, expected, criteria, fixture,
                      {"kind": "executable", "tools": tool_versions}, checks)
```

Freeze the shared task as `prompt` without an invocation. Set `expected` to the qualified skill name from the Codex inventory or a map from variant to name when names differ, e.g. `{"upstream": "bulletin", "adapted": "team:bulletin"}`. For baseline-only cases use `"none"`. The runner prefixes each skill variant’s task with `$<name> ` and leaves the baseline unchanged. Save the exact prompt from `prepared[2][1]` for each job. Only cases frozen with `invoke_by_name` set to true can run.

Supply a dedicated directory containing executable `verify` and all files it uses, including tests and configuration. Reserve `grading.json` for the runner. For manual scoring pass `{"kind": "manual", "evaluator": settings, "rubric": rubric}` instead and omit the checks directory unless supporting files are needed. Include evaluator identity, prompt and model/effort when applicable. Obtain confirmation for any model calls.

For independently scored criteria, pass a dictionary of stable criterion IDs and descriptions. Use a hybrid grading rule with the same keys, even when a criterion uses just one component.

```python
criteria = {"facts": "Retains the effective date", "workflow": "Reviews before editing"}
grading = {"kind": "hybrid", "components": {
    "facts": [{"kind": "executable", "script": "check-date"},
              {"kind": "manual", "rubric": "Preserves the exception", "evaluator": settings}],
    "workflow": [{"kind": "trace", "order": ["inspect", "edit"], "forbid": ["publish"]}],
}}
cases[key] = b.freeze(run_dir, key, prompt, expected, criteria, fixture, grading, checks)
```

The runner checks every qualified name and resolved path for isolation. Codex may list skills with or without descriptions. It reports activation only for the invoked skill and visible skills named in trace rules. A baseline with no activation rules has an empty activation record.

Use actual tool names from the runtime. Order means an ordered subsequence of calls. To require activation, use `{"kind":"trace","skill":"docs:review","expect":"loaded"}`. A complete trace showing no delivery records `unused` and fails this check. The runner rejects `expect: unused`. A trace rule with activation, order and forbidden actions must satisfy all three. Use separate criteria for independent rules. A single top-level manual, executable or trace grader assesses one joint criterion called `overall`.

Save returned case records in `environment.json`. The fixture hash covers exact bytes. The grader hash covers every relative path, including empty directories and the generated configuration. Each entry records a file SHA-256 or null for a directory, plus executable or directory search bits. Older hashes omit directories. Treat a mismatch as a different measurement. The combined hash covers prompt, invocation mode, expected activation, criteria and both hashes as compact sorted UTF-8 JSON with literal Unicode.

## Prepare every job

Use a fresh temporary root. In the example, `control` is the clean runtime reference. The separate `controls` argument holds fixtures for testing the grader. Supply absolute forbidden paths for host skill stores, caches, project roots, grading sources and other sensitive locations. Review mounts and the contents of `/usr`. Mount only required toolchains and dependency mirrors read-only. The inference sandbox shares networking for Codex. Use an approved restricted connection and a minimal private profile for runtime authentication. Never copy the active home.

```python
empty = root / "empty"
empty.mkdir()
control = b.preflight(b.sandbox(empty, home=root / "control"), "Hello", hidden)
env = b.Environment(
    variables={"XDG_CACHE_HOME": "/tmp/cache"}, writable=("/tmp/cache",),
    capabilities={"draft": ("sh", "-ec", "cat source.md > draft.md; test -s draft.md")})
job = b.Job(key, model, effort, root / "work-1", root / "home-1",
            environment=env, controls={"facts": {"pass": good_fixture, "fail": broken_fixture}})
jobs = [job]  # Include every selected case and confirmed pair with distinct paths.
validations = {}  # Empty only for a baseline-only plan.
for job in jobs:
    if job.pins:
        key = b.variant_digest(job.pins)
        if key not in validations:
            validations[key] = review_variant(job.pins)
ready = b.prepare(run_dir, cases, jobs, control, hidden, validations=validations)
```

Supply the host-side `review_variant` in the example using [static validation](../../../references/static-validation.md). Return a mapping of check groups to verdicts (`pass`, `fail` or `unverified`). Include `skills` and `resources` for every variant and `package` for plugins. Include any additional failed checks. Archive findings even on failure. The runner verifies the recorded passes against the installed file inventory. It does not perform the review itself.

Use a new work path and private home for each job. Configure each profile for its confirmed model and effort before preview. For a plugin, stage a reviewed copy with `staged = b.stage_package(source, marketplace / "plugins" / name)`. It omits every `evals/` directory and Adapt Skill’s own `skills/benchmark-skill/tests/`. Other test directories remain available for runtime use. Inspect the remaining files for answers stored elsewhere. Install from that marketplace following the [isolation steps](benchmark.md). Use `staged` as the pin source and hide the marketplace during inference. Choose a distinct `job.variant` for each non-baseline revision. Set `job.pins` to a mapping from absolute in-sandbox installation roots to frozen host source directories and `job.extra` from qualified names to absolute in-sandbox SKILL.md paths. Review readable roots for aliases, staging copies and stale revisions. Ensure the package itself exposes no grading material for the selected cases. Supply optional `job.mounts` as host path and sandbox destination pairs.

Set `Environment.paths` to extra absolute binary directories and `limits` to positive per-process limits (`cpu` in seconds, `as` and `fsize` in bytes, `nofile` in descriptors). Use private directories under `/tmp`. Keep secrets out of configuration. Use `capabilities` for representative operations on disposable copies. Reserve `job.probes` for read-only commands in the job’s environment. Record nonsecret settings and results.

Supply grader controls for each executable component as shown above. For a single executable grader, pass the inner pass/fail map directly. Include a failing control where available. Omit grader controls for manual and trace grading. Each control uses a fresh offline sandbox. Review the preview evidence in each prepared tuple and save it before launch. Rebuild failed setups with fresh paths.

## Launch and grade

Pass the confirmed ordered list of (model, effort) tuples as `pairs`. Prepare every potential job for each pair. Use the same case ID across baseline and skill variants. Standalone baseline tests measure every configuration. Pass only the case IDs intended for sequential elimination as `pruning_cases` to `batch`. Each must have a baseline job. Use separate IDs when a task serves both pruning and skill impact.

For skill impact tests, pass their case IDs as `impact_cases` to `batch` to retain both sides of each comparison. Use distinct IDs for change impact tests and omit their baseline jobs.

Pass the confirmed counts by case ID to `batch`, for example `repetitions={"change": 3}`. Use the plan as the source of counts. Without a count the scheduler can detect gaps and unequal variants but cannot detect a final repetition omitted everywhere. Prepare a fresh job per repetition with a private home and workspace. Set `job.repetition` starting at 1, matching numbers across configurations and variants. Record repetition numbers separately from retries. A verified failure stops that criterion on later configurations for pruning only.

```python
def record(job, attempt, verdicts):
    # Append to the run's results. Include job.case, job.variant and the pair.
    save_attempt(job, attempt, verdicts)

rows = b.batch(ready, pairs, run_dir, cases, record, manual=review)
```

Include `b.consistency(rows)` in the report for repeated cases. Pass the final batch rows, replacing invalid rows with their verified retries while retaining every attempt in the archive. The summary groups by case, variant, model and effort. It counts skips and unverified verdicts separately. It lists criteria with fewer than two verified verdicts separately because their consistency is unknown.

Provide a host-side `review(criterion_id, component, prepared, attempt)` callback for rubric grading. Inspect private `attempt["events"]` and `prepared[0].work`, then return `("pass", evidence)` or `("fail", evidence)`. For human or agent review, pause the driver for the verdict. Keep raw events private.

Read `attempt["status"]` for `completed` or `invalid`. This replaces the former `verified` boolean. The record callback receives the attempt without raw events and a verdict for each active criterion. Component details use `verdict` and manual judgments include `evidence`. The returned rows also include `skipped` for criteria omitted by the scheduler. A fully skipped job has no record callback. See the [glossary](../../../GLOSSARY.md#grading) for verdict meanings.

The runner compares the materialized fixture with the sandbox workspace during preparation and again before inference. Keep probes read-only, including Git metadata. Put approved project instructions in the fixture. Home-level AGENTS files and installed evals directories block launch. The runner compares instruction hashes from the preview with the actual session.

The runner reads the private session rollout, checks the actual model configuration, prompt, initial inventory and completion, and identifies skill reads or injections. For a parser repair, keep the private attempt locally, call `attempt.update(b.verify(prepared, attempt))` and rescore with `b.score(prepared, attempt, run_dir, cases, active_ids, review)`. Never substitute preview evidence for missing session data.

Executable grading uses a disposable copy of the completed workspace offline. The runner executes `/checks/verify CASE_ID` or the configured script from `/work`. Dispatch only recognized IDs. Emit exactly one JSON object such as `{"case":"example","outcome":"pass"}` or the corresponding `fail` with exit zero. Send diagnostics to stderr. Exit 2 for unknown IDs and another nonzero code for infrastructure errors. Reserve `fail` for demonstrated criterion violations.
