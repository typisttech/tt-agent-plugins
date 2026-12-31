# Benchmark runner

Import [benchmark.py](../scripts/benchmark.py) from a host-side Python driver. Keep the driver and run archive outside the sandbox. The Linux backend needs Bubblewrap, Git, Python 3.11+ and standalone Codex with its command helpers. Follow the [benchmark procedure](benchmark.md) for confirmation, static validation and archiving.

## Prepare the run

Use a fresh run directory and put the skill's `scripts/` directory on the Python import path. Supply the confirmed model and effort pairs in order. This example uses manual review.

```python
import benchmark as b
from benchmark_results import Results

case = b.freeze(run_dir, "notes", "Draft release notes.", "Group by audience",
                fixture, {"kind": "manual", "rubric": rubric, "evaluator": "human"})
plan = b.Plan(run_dir, {"notes": case}, {"baseline": (), "docs": (plugin_dir,)},
              pairs, validate=review_sources, manual=review_answer)
benchmark = b.prepare(plan)
results = Results(benchmark)
for job in results.jobs:
    results.run(job)
results.write_report()
```

In the fixture JSON file, `files` maps relative paths to UTF-8 text. Optional `modes` set permissions. Apply `working_tree_changes` after the base commit, using null for deletions. Declare sample `SKILL.md` files as `skill_inputs` outside discovery directories. Keep them independent of the installations under test. The runner rejects exact copies of an installed skill’s instructions anywhere in the fixture, including its Git base.

For baseline-only runs use `{"baseline": ()}` and omit the validation callback. Otherwise `review_sources(staged_sources)` performs [static validation](../../../references/static-validation.md) and returns a verdict for each applicable group. Require passing `skills` and `resources` checks, plus `package` for plugins. Include all failures and keep the findings with the run. Never substitute unconditional passes.

Use the ordered jobs captured at preparation. To change the schedule, prepare a new run. If several variants share one source directory, its staged contents must match in all of them. The driver checks that every selected configuration has matching cases, variants and numbered repetitions. Reject duplicate jobs, missing repetitions and variant labels that refer to different sources. A retry keeps the job identity and gets a new attempt ID. Set `repetitions={"notes": 3}` on the plan to run a case three times per configuration and variant.

For conditional pruning, use the [driver](../scripts/benchmark_driver.py) instead of the ordinary loop. The example assumes a prepared plan with a baseline and three distinct cases with the listed criterion keys. Cases outside `pruning_cases` use all their criteria.

```python
from benchmark_driver import prune

audience = {
    "release": ("group", "feature"),
    "migration": ("audience", "upgrade"),
    "hotfix": ("group", "bugfix"),
}
rows = prune(plan, results, pruning_cases=audience, groups=[("routine", audience)])
results.write_report(rows)
```

For each shared criterion supply its risk (`routine`, `subtle`, `high`) and a mapping from every related case ID to its (local criterion key, scenario ID) tuple. Include them all in `pruning_cases`. Assign rewordings and duplicates the same scenario ID so failures count and passes add no scenarios. Check distinctness before launch and archive the mapping. Leave protected criteria ungrouped. Follow [pruning thresholds](../../prune-skill/SKILL.md#decide-each-behavior). The driver compares ungrouped, high-risk and insufficiently tested criteria across installations. Any gap or failure retains the whole group. Only verified failures skip later baseline configurations.

| Input to preparation | Work shared within one run |
| --- | --- |
| Cases | Freeze the exact prompt, criteria, fixture, project instructions and grader inputs |
| Runtime environments | Check each distinct runtime, required commands and representative capabilities on disposable fixtures |
| Graders | Run controls once per distinct grader and environment |
| Variants | Stage and validate each distinct nonempty set of pinned sources once, then install it once |

Use an empty source list for the baseline. For other variants, supply pinned standalone skills, plugins or both. Keep graders and control fixtures outside installed content. Staging excludes `evals/` subtrees and the benchmark runner’s own development tests. Install through a private marketplace, enable only the selected plugins and keep the marketplace outside the inference sandbox. Check installation success and record the frozen source identities. Do not query prompt inventories or inspect activation.

## Configure checks and grading

Use `environments={case_id: b.Environment(...)}` for required tools. Supply named `capabilities` as argument lists. Each capability check starts from a fresh fixture. Put required files in the fixture. Add version probes for tools that shell commands or graders call indirectly.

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

## Reuse a selected archive

1. Get explicit permission to use a specific archive.
2. Reserve a new report directory and prepare the requested plan.
3. Use `Results(benchmark, approved_archive=archive_dir)` in the [ordinary or pruning example](#prepare-the-run). The driver saves the selections in `reuse.json`. Call `write_report()` after the archive checks.
4. Review the original attempt links, timestamps, and coverage gaps. Get separate confirmation before filling those gaps with live jobs.

After confirmation, keep the same prepared benchmark and create `Results(benchmark, fill_gaps=True)`. For an ordinary evaluation, call `run(job)` for the planned jobs. For pruning, call `prune(plan, results, pruning_cases=..., groups=...)` with the original mapping. The driver rechecks saved evidence and runs approved criteria that still lack verified outcomes. A verified historical failure still blocks a cut. Pass the pruning rows to `write_report()` to save the skip decisions. A new `Results(benchmark)` can regenerate the report with both sources and those decisions.

The [results driver](../scripts/benchmark_results.py) checks the case and grader snapshots against their hashes. Reuse requires matching model, effort, installation, runtime fingerprint, and repetition. The fingerprint covers the executables and output of capability checks and version probes on the case fixture. The attempt checksum covers the original response, evidence, and verdicts.

Multiple eligible attempts for one repetition leave a gap. The report lists their verdicts and original attempt links as historical evidence. A fresh result leaves those conflicts visible. An unreadable attempt can hide a conflicting verdict, so use archives with damaged records for historical context.

If a selected archive records a failure inherited from another run, leave the affected criteria unverified. Read the selected archive's local record of that failure. Get separate permission to inspect any earlier archive.

## Write the report

For live jobs, inspect `environment.json` before launch and keep the prepared files fixed. The runner checks the Codex executables and installation before launch, then mounts them read-only. It rechecks fingerprinted dependencies before execution and around grading. Each fresh attempt has a record under `attempts/`. A retry keeps the job identity and gets a new attempt ID.

Use `write_report()` to generate `results.csv` and `report.md`. The driver checks the frozen inputs and run configuration before publishing verdicts. The CSV links original attempts and leaves unavailable counts blank. The report shows cached input, uncached input, and output totals for fresh and reused attempts.

Comparisons put the baseline first and follow the plan order for other variants. Match each criterion with one verified verdict per variant and show both origins when they differ. Report token deltas only when one completed attempt on each side supplies the comparison.

Apply saved pruning skips before counting reused verdicts. Keep the skipped archived verdicts and original links as historical evidence. When pruning skips every verified criterion from an archived attempt, exclude that attempt from reused usage totals.
