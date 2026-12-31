# Benchmark runner

Import [benchmark.py](../scripts/benchmark.py) from a host-side Python driver. Keep the driver and run archive outside the sandbox. The Linux backend needs Bubblewrap, Git, Python 3.11+ and standalone Codex with its command helpers. Follow the [benchmark procedure](benchmark.md) for confirmation, static validation and archiving.

## Prepare the run

For holdout and investigation plans, budget only fresh work. For other plans, prepare the full agreed request even with zero launches left. Include lookup time only when reuse is eligible. If time is insufficient, stop and ask before preparation.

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

Use the ordered jobs captured at preparation. To change the schedule, prepare a new run. If several variants share one source directory, its staged contents must match in all of them. The driver checks that every selected configuration has matching cases, variants and numbered repetitions. Reject duplicate jobs, missing repetitions and variant labels that refer to different sources. Set `repetitions={"notes": 3}` on the plan to run a case three times per configuration and variant.

## Choose one source

For holdout and investigation plans, skip `history` and go directly to [case selection](#select-whole-case-groups). Conflicting originals cannot block these runs.

For other plans, check the full request with [benchmark_archive.py](../scripts/benchmark_archive.py). Inspect only direct siblings under the project runs directory.

```python
from benchmark_archive import history

offers = history(benchmark)
```

Each offer maps an original run ID to its completion record digest. Check the original report for times. After the user authorizes one ID, call `history(benchmark, approved=(run_id, offers[run_id]))`. This checks the offers again and returns the original attempts keyed by job. On conflict or a changed selection, stop and offer a fresh run.

Reuse requires the exact ordered plan, prompts, fixtures, criteria, grading definitions, controls, installations and runtime evidence. Match file and directory permissions for graders and installations. Require one completed attempt per job and verified evidence for every criterion. Match requested model and effort exactly. Missing actual settings stay unknown. Reject contradictory settings. Accept frozen manual and hybrid verdicts under the same rules as executable verdicts. Never call a grader on historical answers.

## Select whole case groups

For authorized reuse, return the original results without selecting cases or charging launches. Apply the [planner](../scripts/benchmark_budget.py) directly for holdouts and investigations, or after lookup for other fresh runs.

For a bounded fresh run, use the full plan as the draft. List each case once in priority order. Give each group a duration estimate in whole seconds for all its jobs. If only one limit applies, use the full draft cost plus reserves for the other dimension. Before freezing, declare the maximum agent judgments per attempt for each case in `judgments`. Omitted cases default to zero. For frozen cases the planner counts every agent component, including those paired with executable checks. It uses the larger of the declared and frozen counts. Human and executable checks add no launches.

For example, two configurations and two variants with one repetition give four jobs per case. Three cases require 12 task launches. Two judgments per `rename` attempt and one per `conflict` attempt add 12 launches. Budget 24 launches before reserves, even if pruning could skip work.

```python
from benchmark_budget import Budget, launches, planned_launches, select_cases

judgments = {"rename": 2, "conflict": 1}
total = planned_launches(plan, judgments=judgments).total()
selected = select_cases(
    plan, [(("rename", "conflict"), 180), (("format",), 60)],
    judgments=judgments, remaining=Budget(40, 900),
    final=Budget(12, 480), investigation=Budget(4, 180),
)
```

The planner skips groups that exceed either allowance and tries the next group. An empty selection stops fresh execution. If all cases fit, keep the prepared plan. For a subset, show omissions and wait for separate confirmation of the reduced scope. Freeze and prepare a new plan in a new directory. Preserve case order and repetitions. Check its jobs against the selected jobs in the full plan. Recheck time and verify [run approval](benchmark.md#choose-the-evidence) before launch.

## Run fresh jobs

Pass the remaining `Budget` to `fresh` after deducting preparation time and reserves. Allow five seconds for reporting by default. Increase `allowance` for larger reports. The runner reserves launches before dispatch and caps each inference timeout at the remaining time less that allowance. Keep a separate bound for setup, human review and reporting.

Use `workers=4` by default or `workers=1` for serial execution. Set lower model limits with `per_model={"model": 2}`. Each batch finishes before the next starts. During pruning, cases that share a criterion run separately within each configuration.

After `fresh`, subtract `launches(attempts)` once. Include agent judgments when budgeting. Keep the running balance outside the archive.

For a separately approved fresh run, call `fresh` once.

```python
from benchmark_archive import fresh

attempts = fresh(plan, benchmark, budget=remaining)
```

For conditional pruning, use the following call instead. The example assumes a baseline and three distinct cases.

```python
from benchmark_archive import fresh
from benchmark_driver import baseline_passes

audience = {
    "release": ("group", "feature"),
    "migration": ("audience", "upgrade"),
    "hotfix": ("group", "bugfix"),
}
attempts = fresh(plan, benchmark, budget=remaining, pruning_cases=audience, groups=[("routine", audience)])
passed = baseline_passes(benchmark, attempts, "routine", audience)
```

For each shared criterion supply its risk (`routine`, `subtle`, `high`) and a mapping from every related case ID to its (local criterion key, scenario ID) tuple. Include them all in `pruning_cases`. Assign rewordings and duplicates the same scenario ID so failures count and passes add no scenarios. Check distinctness before launch. Keep the current mapping in the pruning decision record. Apply `baseline_passes` to fresh or authorized original attempts. A pass establishes coverage only. Leave protected criteria ungrouped. Follow [pruning thresholds](../../prune-skill/SKILL.md#decide-each-behavior). The driver compares ungrouped, high-risk and insufficiently tested criteria across installations. Any gap or failure retains the whole group. Only verified failures skip later baseline configurations.

### Handle interruptions

After launch approval, let the first scheduled job run alone for each distinct environment to check connectivity. It counts as an attempt. Never send a separate inference probe or retry a launch.

Stop dispatch on a shared infrastructure failure or two consecutive matching ambiguous diagnostics. Track task diagnostics separately from each judge model and effort pair. A successful judge call resets that pair's streak, even when the verdict is fail. If a judge is unsupported, leave its remaining judgments unverified and continue other judges and tasks.

An unsupported task model stops that task configuration. Isolate case failures. On rate limits, wait for the provider cooldown and halve concurrency down to one. Apply shared stops and cooldowns before the next agent judgment, even within an attempt.

If `fresh` raises `Interrupted`, inspect `interrupted.json` and the linked attempt IDs. Deduct charged and outstanding launches. Keep the directory without a completion marker. Never resume it or reuse passes. Matching verified failures still block pruning.

## Prepare installations

Use an empty source list for the baseline. For other variants, supply pinned standalone skills, plugins or both. Keep graders and control fixtures outside installed content. Staging excludes `evals/` subtrees and the benchmark runner’s own development tests. Install through a private marketplace, enable only the selected plugins and keep the marketplace outside the inference sandbox. Check installation success and record the frozen source identities. Do not query prompt inventories or inspect activation.

## Configure checks and grading

Keep machine settings in the host driver. Supply `environments={case_id: b.Environment(...)}` for required tools. Set `provider_url` to a credential-free HTTPS Responses endpoint and list required variable names in `required_variables`. Use only nonsecret `variables`. The runtime supplies the public proxy placeholder for authentication. Use this backend only with a compatible proxy.

Preparation checks the isolated runtime, provider configuration and required variables offline. It records probe status without command output. Supply named `capabilities` as command argument lists. Each runs on a fresh fixture, independent of runtime probes and other capabilities. Put required files in the fixture. Use probes only for diagnostics.

Mount reviewed toolchains read-only with `mounts=((source, "/deps/tools"),)` and add binary directories to `paths`. Keep dependencies separate from host profiles, the archive, selected sources, graders and control fixtures. Keep sockets, devices and other special files out of dependency mounts. All hard links to a dependency file must stay inside its mount. The runner pins resolved dependency paths during preparation. Keep their contents fixed throughout the run. The sandbox clears inherited settings. Use proxy-managed authentication and keep credentials out of fixtures, diagnostics and archives.

For an executable grader, supply `{"kind": "executable", "tools": tool_versions}` and pass a dedicated checks directory as the last argument to `freeze`. Reserve `grading.json` for the runner. The default executable `verify` receives the case ID as its argument and the final response on standard input when available. Emit only `{"case":"notes","outcome":"pass"}` or the corresponding `fail` with exit zero. Exit 2 for unknown IDs and use a different nonzero code for infrastructure errors. Set `controls={case_id: {"pass": good_fixture, "fail": broken_fixture}}` on the plan. Include the failing control when available. For a grader that reads standard input, add a `final_response` string to each control fixture. Keep sample answers out of the task fixture.

For independent criteria, give `freeze` a mapping of IDs to expectations and a grading rule with the same IDs. Use one or both component kinds per criterion. Key the controls within each case by executable criterion ID.

```python
grading = {"kind": "hybrid", "components": {
    "facts": [{"kind": "executable", "script": "check-facts"}],
    "style": [{"kind": "manual", "rubric": rubric, "evaluator": "human",
               "evidence_files": ["notes.md"]}],
}}
```

Apply the [frozen evidence rule](case-design.md#select-evidence-before-launch) in `review_answer(criterion_id, component, work, final_response, *, identity)`. Here the callback reads `component["evidence_files"]` under `work` and sends only those contents and the rubric to the reviewer. Return the verdict and supporting evidence as a pair. Bind each judgment to `identity`, the run ID, attempt ID and job tuple. Identical responses can come from different workspaces. Never look up a verdict by answer text.

Use `manual` for human review only. For approved agent judgment set `evaluator="agent"` in the manual component. Set `model` and `effort` on each agent component. The judge must use those frozen settings. Changing either makes past results ineligible for reuse. Supply `judge(identity, criterion_id, component, work, final_response, timeout)` on the plan. Limit each call to one inference within the supplied timeout. Return the verdict, supporting evidence and usage counters or `None` for unknown usage. The runner charges each call and permits at most two at once.

Links inside `/work` remain usable in the grading copy. A link that escapes it leaves the component unverified. A single top-level grader uses the criterion ID `overall`. A hybrid criterion requires all its components to pass. Missing evidence leaves the criterion unverified.

## Record results

Inspect `environment.json` before launch. The host driver must keep prepared files unchanged. The runner checks the prepared Codex executables and installation metadata before launch and mounts the files read-only inside the sandbox. Concurrent host edits during execution can still affect the result. The runner saves each attempt under `attempts/`. Failed executions retain available session and model metadata and contribute no scores.

The driver writes one row per job in `results.csv`, including skips. The [report writer](../scripts/benchmark_archive.py) links evidence in `report.md` and summarizes outcomes and measured usage. `complete.json` binds the original run ID and finish time to the file hashes. Treat the archive as read-only. Only use trusted originals. The hashes detect changes to the recorded files but cannot authenticate their author.

## Keep a study

After completion, `fresh` writes `studies/<run-id>.json` beside `runs/`.
It records installation and case hashes, requested configurations, verdicts
by criterion ID, and separate attempt and judgment tokens. Null counters
mean unknown. Resolve evidence paths from the original run directory.

Keep prompts, fixtures and criteria in the project suite. Review identifiers
before sharing a study. Record known limitations, revision names, evidence
availability and interpretation in a companion note. Link decisions separately.
Retaining the full archive is optional. Only intact originals qualify for reuse.
