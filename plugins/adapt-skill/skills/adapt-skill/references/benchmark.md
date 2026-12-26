# Evaluation choices

Offer available checks in plain language. Explain missing prerequisites. Accept any combination or none. Wait for unresolved choices. Evaluation alone permits reports only.

| Check | Purpose |
| --- | --- |
| Static review | Repetition, contradictions and unnecessary instructions |
| Static validation | Structure, links, naming and estimated context cost without inference |
| Baseline | Identify guidance the models already follow |
| Discovery | Measure intended and unwanted activation |
| Behavioral comparison | Compare unaided, upstream and adapted behavior |
| Regression | Compare revisions on changed cases or the full suite |

Include discovery by default when comparing a plugin with upstream. Honor narrower requests. For static checks alone, skip live setup.

## Static validation

Use `$plugin-eval:evaluate-skill` for individual skills and `$plugin-eval:evaluate-plugin` for supported bundles. Follow the installed skills’ current instructions for static checks only. Use `$plugin-eval:improve-skill` for findings only when revisions are requested.

If a helper or its tooling is unavailable or incompatible, check frontmatter, links, resources, collisions and conflicting instructions directly. Validate manifests against destination schemas and verify catalog paths. Preserve the package format. Report coverage gaps and label estimates.

## Confirm the benchmark plan

List runtime model IDs and supported efforts. Offer the selected model configurations and dated previous settings as options. Ask the user to confirm every model and reasoning effort pair in execution order before each live run, including reruns. Wait for confirmation.

Use sequential elimination for every baseline. After the first verified failure, skip that criterion on later baseline jobs. Continue independent criteria. Resolve all baselines before running other variants. Skip jobs with no remaining criteria. Schedule discovery and direct revision checks as separate cases without a baseline when they have no unaided criterion.

Design [realistic tasks and graders](case-design.md) before running. Keep the evaluated plugin’s domain-specific cases, fixtures, capability requirements and grading logic with its evals.

For reruns, offer the archived inputs or the current suite if the choice is unclear. Treat history as reference material. For replay, check the selected inputs against their recorded hashes. Disclose missing or reconstructed inputs, including unpinned graders. Leave older runs intact. Never silently substitute current cases.

Run fresh unless explicitly asked to reuse verified results matching configurations, inputs, fixtures, criteria and graders. Cite reused evidence and original timestamps.

Pin revisions or content hashes before editing. Review third-party code. Use fresh sessions and identical disposable fixtures without secrets or external side effects.

## Prepare every job before inference

Use the [benchmark runner](runner.md) to freeze selected inputs, prepare private workspaces, test graders and verify each job’s environment. Probe the complete Codex runtime, including command helpers, and exercise required tools and dependencies in the isolated environment. Use representative operations on disposable copies with the session’s permissions, paths, limits and cache settings. A version string alone cannot demonstrate readiness. Repair failures and repeat preflight before launching any session.

For executable checks, require an explicit verdict for the requested ID. Exercise a known passing grader control, an unknown ID and a known failing grader control where available. Record coverage gaps. Block launch if a grader control fails. During scoring, a silent success, missing tool, timeout, crash or mismatched ID leaves the criterion unverified. For judgment calls, freeze the rubric and evaluator configuration and record evidence for each criterion.

## Isolate and verify each job

1. Establish a clean runtime reference with the pinned Codex build, empty user and Codex homes and an empty workspace outside existing repositories. Inventory only verified runtime built-ins from the fresh system skill directory. Never derive the allowlist from the active profile or accept everything shared by variants.
2. Give each job private `HOME`, `CODEX_HOME`, config, cache and workspace. Keep global skill directories, inherited plugins, parent project instructions and repository skill paths out of the runner’s filesystem view. Use a disposable container or equivalent read isolation. Verify external skill roots are inaccessible from inside the runner. Changing discovery paths alone cannot prevent direct reads.
3. For the baseline allow only verified runtime built-ins. For each other skill variant add only its pinned skills. Stage the reviewed plugin without evaluation material. Pin that distribution and install it via its marketplace in the private profile. Only standalone upstream skills may use loose files. Verify enablement. Restrict marketplace access to installation. Remove staging copies from the runner’s view.
4. Inspect accessible skill roots, workspaces and caches for other revisions, including disabled or shadowed copies. Reject any extra copy, even one absent from the prompt. Compare the exact directory and file inventory and SHA-256 hashes of the installed manifest, skills, scripts and references against the pinned source. A matching version string is insufficient.
5. Before each launch, inspect `codex debug prompt-input` inside the job’s environment with the same environment, working directory, configuration and prompt. Resolve aliases and symlinks. Compare the **entire** visible inventory against the allowlist by qualified name, canonical origin and hash. Normalize only private root prefixes. Reject duplicates, missing entries, shadowed names, outside paths and any extra skill, even if unrelated or never invoked.
6. Block execution on mismatch or unverifiable isolation. Record the expected and observed inventories, accessible roots, revision hashes, read checks and differences. Repair and recheck before launching. Cross-check the actual session’s initial inventory against the preview. Exclude invalid attempts from scores and pruning and rerun affected cases.

Use the runner’s session verification before grading. Reprocess a trace after a parser error before repeating inference. A model configuration or prompt mismatch invalidates the attempt. Missing usage affects cost reporting only. Score activation separately. Verify successful reads or injected content against pinned paths and hashes. With complete traces, no activation is a miss on positive prompts and a pass on negative prompts. Incomplete evidence leaves discovery unverified.

## Selected checks

- Baseline and behavioral comparison — Map criteria to instructions. When all confirmed model configurations pass a criterion, remove matching guidance and duplicates without further testing. For evaluation alone recommend cuts. Protect preferences and safeguards. Report invalid attempts, unverified criteria and skipped criteria separately. Only a pass supports removal. For comparisons test remaining criteria with upstream alone and adapted alone.
- Discovery — Use natural prompts without skill names or injected guidance. Score activation independently of behavior.
- Regression — Apply identical criteria to both revisions. Report improvements and regressions.

## Interpret the evidence

Report [exposure, activation, adherence and effectiveness](../../../docs/benchmark-design.md#what-does-each-observation-establish) separately. Use the inventory and access checks for exposure, then the trace for activation. Assess adherence only for activated instructions with relevant behavioral evidence. Compare matched baseline and skill variant verdicts for effectiveness. Leave unanswered questions explicit. A baseline-only run cannot establish improvement.

## Archive the run

Before launching, reserve a new directory under the evaluated plugin’s `evals/runs/` named with UTC start time and a unique suffix. Keep it outside the runner’s view. Freeze inputs before any edits or execution, including uncommitted and generated inputs. Preserve prior runs.

- `cases.md` — Snapshot only selected cases with stable IDs, exact user prompts, expected activation, all grading criteria and fixture links. Keep IDs across edits and reordering. Give new cases new IDs.
- `fixtures/` — Save each clean starting workspace as data, including local instructions, build inputs and pending changes. Use relative paths and preserve file modes when relevant. Include setup steps and seeds. Exclude credentials, private traces and unrelated files. Mark unavailable inputs and replay limitations explicitly.
- `checks/<id>/` — Freeze the case's grader, dependencies, configuration and rubric. Keep answers and checks outside the model's filesystem during inference.
- `environment.json` — Record the benchmark plan, including the confirmed configuration order, pinned revisions or content hashes, Codex and tool versions, requested and actual model/effort pairs, UTC times, installation and isolation evidence, and per-case hashes.
- `results.csv` — Append every attempt including failures. Link session and case IDs, skill variant, actual model configuration, ISO 8601 UTC start and finish, attempt status, activation evidence, criterion verdicts, observed usage and any replacement ID.
- `report.md` — Link the snapshots and results. Summarize by model configuration, explain gaps, skips and cuts. Link this report in the response.

Use the runner’s per-case fingerprints. Compare stable IDs, prompt, expected activation, criteria, fixture and grader hashes separately. A changed grader changes the measurement even if the written criteria match. Compare scores directly only for matching inputs and grading. Mark missing fingerprints as unknown. Treat cases outside a partial run as untested.
