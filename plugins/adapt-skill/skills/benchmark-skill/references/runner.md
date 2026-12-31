# Benchmark runner

Import [benchmark.py](../scripts/benchmark.py) from a host-side Python driver. Keep the driver and run archive outside the sandbox. The Linux backend needs Bubblewrap, Git, Python 3.11+ and standalone Codex with its command helpers. Follow the [benchmark procedure](benchmark.md) for confirmation, static validation and archiving.

## Prepare the run

Use a fresh run directory and put the skill's `scripts/` directory on the Python import path. Supply the confirmed model and effort pairs in order. This example uses manual review.

```python
import benchmark as b

case = b.freeze(run_dir, "notes", "Draft release notes.", "Group by audience",
                fixture, {"kind": "manual", "rubric": rubric, "evaluator": "human"})
plan = b.Plan(run_dir, {"notes": case}, {"baseline": (), "docs": (plugin_dir,)},
              pairs, validate=review_sources, manual=review_answer)
benchmark = b.prepare(plan)
```

In the fixture JSON file, `files` maps relative paths to UTF-8 text. Optional `modes` set permissions. Apply `working_tree_changes` after the base commit, using null for deletions. Declare sample `SKILL.md` files as `skill_inputs` outside discovery directories. Keep them independent of the installations under test. The runner rejects exact copies of an installed skill’s instructions anywhere in the fixture, including its Git base.

For baseline-only runs use `{"baseline": ()}` and omit the validation callback. Otherwise `review_sources(staged_sources)` performs [static validation](../../../references/static-validation.md) and returns a verdict for each applicable group. Require passing `skills` and `resources` checks, plus `package` for plugins. Include all failures and keep the findings with the run. Never substitute unconditional passes.

Use the ordered jobs captured at preparation. To change the schedule, prepare a new run. If several variants share one source directory, its staged contents must match in all of them. The driver checks that every selected configuration has matching cases, variants and numbered repetitions. Reject duplicate jobs, missing repetitions and variant labels that refer to different sources. Start a new run for a retry. Set `repetitions={"notes": 3}` on the plan to run a case three times per configuration and variant.

## Choose one source

Use [benchmark_archive.py](../scripts/benchmark_archive.py) with the prepared plan. Inspect only direct siblings under the project runs directory.

```python
from benchmark_archive import fresh, history

offers = history(benchmark)
```

Each offer maps an original run ID to its completion record digest. Check the original report for times. After the user authorizes one ID, call `history(benchmark, approved=(run_id, offers[run_id]))`. This checks the offers again and returns the original attempts keyed by job. On conflict or a changed selection, stop and offer a fresh run.

Reuse requires the exact ordered plan, prompts, fixtures, criteria, grading definitions, controls, installations and runtime evidence. Match file and directory permissions for graders and installations. Require one completed attempt per job and verified evidence for every criterion. Match requested model and effort exactly. Missing actual settings stay unknown. Reject contradictory settings. Accept frozen manual and hybrid verdicts under the same rules as executable verdicts. Never call a grader on historical answers.

For a separately approved fresh run, call `attempts = fresh(plan, benchmark)` once. For conditional pruning, use the following call instead. The example assumes a baseline and three distinct cases.

```python
from benchmark_driver import baseline_passes

audience = {
    "release": ("group", "feature"),
    "migration": ("audience", "upgrade"),
    "hotfix": ("group", "bugfix"),
}
attempts = fresh(plan, benchmark, pruning_cases=audience, groups=[("routine", audience)])
passed = baseline_passes(benchmark, attempts, "routine", audience)
```

For each shared criterion supply its risk (`routine`, `subtle`, `high`) and a mapping from every related case ID to its (local criterion key, scenario ID) tuple. Include them all in `pruning_cases`. Assign rewordings and duplicates the same scenario ID so failures count and passes add no scenarios. Check distinctness before launch. Keep the current mapping in the pruning decision record. Apply `baseline_passes` to fresh or authorized original attempts. A pass establishes coverage only. Leave protected criteria ungrouped. Follow [pruning thresholds](../../prune-skill/SKILL.md#decide-each-behavior). The driver compares ungrouped, high-risk and insufficiently tested criteria across installations. Any gap or failure retains the whole group. Only verified failures skip later baseline configurations.

## Prepare installations

| Input to preparation | Work shared within one run |
| --- | --- |
| Cases | Freeze the exact prompt, criteria, fixture, project instructions and grader inputs |
| Runtime environments | Check each distinct runtime, required commands and representative capabilities on disposable fixtures |
| Graders | Run controls once per distinct grader and environment |
| Variants | Stage and validate each distinct nonempty set of pinned sources once, then install it once |

Use an empty source list for the baseline. For other variants, supply pinned standalone skills, plugins or both. Keep graders and control fixtures outside installed content. Staging excludes `evals/` subtrees and the benchmark runner’s own development tests. Install through a private marketplace, enable only the selected plugins and keep the marketplace outside the inference sandbox. Check installation success and record the frozen source identities. Do not query prompt inventories or inspect activation.

## Configure checks and grading

Use `environments={case_id: b.Environment(...)}` for required tools. Supply named `capabilities` as command argument lists. Each runs on a fresh fixture, independent of runtime probes and other capabilities. Put required files in the fixture. Use probes only for diagnostics.

Mount reviewed toolchains read-only with `mounts=((source, "/deps/tools"),)` and add binary directories to `paths`. Keep dependencies separate from host profiles, the archive, selected sources, graders and control fixtures. Keep sockets, devices and other special files out of dependency mounts. All hard links to a dependency file must stay inside its mount. The runner pins resolved dependency paths during preparation. Keep their contents fixed throughout the run. The sandbox clears inherited settings. Use proxy-managed authentication and keep credentials out of fixtures, diagnostics and archives.

For an executable grader, supply `{"kind": "executable", "tools": tool_versions}` and pass a dedicated checks directory as the last argument to `freeze`. Reserve `grading.json` for the runner. The default executable `verify` receives the case ID as its argument and the final response on standard input when available. Emit only `{"case":"notes","outcome":"pass"}` or the corresponding `fail` with exit zero. Exit 2 for unknown IDs and use a different nonzero code for infrastructure errors. Set `controls={case_id: {"pass": good_fixture, "fail": broken_fixture}}` on the plan. Include the failing control when available. For a grader that reads standard input, add a `final_response` string to each control fixture. Keep sample answers out of the task fixture.

For independent criteria, give `freeze` a mapping of IDs to expectations and a grading rule with the same IDs. Use one or both component kinds per criterion. Key the controls within each case by executable criterion ID.

```python
grading = {"kind": "hybrid", "components": {
    "facts": [{"kind": "executable", "script": "check-facts"}],
    "style": [{"kind": "manual", "rubric": rubric, "evaluator": "human"}],
}}
```

The callback `review_answer(criterion_id, component, work, final_response)` returns a verdict and supporting evidence as a pair. Review the response and files before returning. Links inside `/work` remain usable in the grading copy. A link that escapes it leaves the component unverified. A single top-level grader uses the criterion ID `overall`. A hybrid criterion requires all its components to pass. Missing evidence leaves the criterion unverified.

## Record results

Inspect `environment.json` before launch. The host driver must keep prepared files unchanged. The runner checks the prepared Codex executables and installation metadata before launch and mounts the files read-only inside the sandbox. Concurrent host edits during execution can still affect the result. The runner saves each attempt under `attempts/`. Failed executions retain available session and model metadata and contribute no scores.

The driver writes one row per job in `results.csv`, including skips. The [report writer](../scripts/benchmark_archive.py) links evidence in `report.md` and summarizes outcomes and measured usage. `complete.json` binds the original run ID and finish time to the file hashes. Treat the archive as read-only. Only use trusted originals. The hashes detect changes to the recorded files but cannot authenticate their author.
