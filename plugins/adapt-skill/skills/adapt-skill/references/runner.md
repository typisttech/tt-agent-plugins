# Live benchmark helper

Use [benchmark.py](../scripts/benchmark.py) from a temporary host-side Python driver. Keep the driver, answers and run directory outside every instance. The user chooses checks and confirms model/effort pairs conversationally. Only call `launch` after confirmation and successful batch preflight.

The bundled backend targets Linux with bubblewrap, Git, Python 3.11+, a merged `/usr` and standalone Codex with sibling command helpers. For other platforms, use an equivalent isolated backend and preserve the [same checks](benchmark.md). Report blockers if isolation or readiness cannot be established.

## Freeze the measurement

Reserve a fresh run directory. Use a JSON fixture with UTF-8 `files`, optional `working_tree_changes` (null deletes a file) and optional integer `modes`, all keyed by relative path. Put setup inputs and seeds in the fixture. Materialize unsupported formats separately without dropping data.

Import the module with the skill's scripts directory on Python's import path. Substitute reviewed inputs in these examples.

```python
import benchmark as b

cases = {}
cases[key] = b.freeze(run_dir, key, prompt, expected, criteria, fixture,
                      {"kind": "executable", "tools": tool_versions}, checks)
```

Supply a dedicated directory containing executable `verify` and all files it uses, including tests and configuration. Reserve `grading.json` for the helper. For manual scoring pass `{"kind": "manual", "evaluator": settings, "rubric": rubric}` instead and omit the checks directory unless supporting files are needed. Include evaluator identity, prompt and model/effort when applicable. Obtain confirmation for any model calls.

Save returned case records in `environment.json`. The fixture hash covers exact bytes. The grader hash covers sorted relative paths, file SHA-256 values and executable bits, including the generated configuration. The combined hash covers prompt, expected activation, criteria and both hashes as compact sorted UTF-8 JSON with literal Unicode.

## Prepare every instance

Use a fresh temporary root. Supply absolute forbidden paths for host skill stores, caches, project roots, grading sources and other sensitive locations. Review mounts and the contents of `/usr`. Mount only required toolchains and dependency mirrors read-only. The inference sandbox shares networking for Codex. Use an approved restricted connection and a minimal private profile for runtime authentication. Never copy the active home.

```python
empty = root / "empty"
empty.mkdir()
control = b.preflight(b.sandbox(empty, home=root / "control"), "Hello", hidden)
job = b.Job(key, model, effort, root / "work-1", root / "home-1",
            probes=(("git", "--version"), *dependency_probes),
            controls={"pass": good_fixture, "fail": broken_fixture})
jobs = [job]  # Include every selected case and confirmed pair with distinct paths.
ready = b.prepare(run_dir, cases, jobs, control, hidden)
```

Use a new work path and private home for each job. Configure each profile for its confirmed model and effort before preview. For a plugin, install it in that profile first following [isolation steps](benchmark.md). Set `job.pins` to a mapping from absolute in-sandbox installation roots to frozen host source directories and `job.extra` from qualified names to absolute in-sandbox SKILL.md paths. Review readable roots for aliases, staging copies and stale revisions. Ensure the package itself exposes no grading material for the selected cases. Supply optional `job.mounts` as host path and sandbox destination pairs.

Use non-mutating probe argument lists that exercise actual dependencies. For executable grading, supply a passing fixture and a failing fixture when possible. Omit controls for manual grading. Each control uses a fresh offline sandbox. Review the preview evidence in each prepared tuple and save it before launch. Rebuild failed setups with fresh paths.

## Launch and grade

```python
for prepared in ready:
    job, evidence, _ = prepared
    attempt = b.launch(prepared)
    # Verify the actual session before scoring. Keep raw events private.
```

Record failed launches too. Match the initial session skill block via `b.inventory(block)` against `evidence["visible"]`. Verify actual model, effort, access and activation from the private session trace. A preview alone cannot establish these. Keep session IDs, usage and timestamps, excluding raw events.

After the session exits, grade a disposable copy of the resulting workspace. Mount only its frozen checks and required tools. For executable cases use

```python
outcome = b.grade(prepared, run_dir, cases)
```

The helper runs `/checks/verify CASE_ID` from `/work`. Dispatch only recognized IDs. Emit exactly one JSON object such as `{"case":"example","outcome":"pass"}` or the corresponding `fail` with exit zero. Send diagnostics to stderr. Exit 2 for unknown IDs and another nonzero code for infrastructure errors. Reserve `fail` for demonstrated criterion violations. Review evidence before using any score for pruning.
