# Evaluation choices

Offer available checks in plain language. Explain missing prerequisites. Accept any combination or none. Wait for unresolved choices. Evaluation alone permits reports only.

| Check | Purpose |
| --- | --- |
| Static | Structure, links, naming and estimated context cost without inference |
| Baseline | Identify guidance the models already follow |
| Discovery | Measure intended and unwanted activation |
| Behavioral comparison | Compare unaided, upstream and adapted behavior |
| Regression | Compare revisions on changed cases or the full suite |

## Static validation

Use `$plugin-eval:evaluate-skill` for individual skills and `$plugin-eval:evaluate-plugin` for supported bundles. Follow the installed skills’ current instructions for static checks only. Use `$plugin-eval:improve-skill` for findings only when revisions are requested.

If a helper or its tooling is unavailable or incompatible, check frontmatter, links, resources, collisions and conflicting instructions directly. Validate manifests against destination schemas and verify catalog paths. Preserve the package format. Report coverage gaps and label estimates.

## Live setup

List runtime model IDs and supported efforts. Offer the adaptation targets and dated previous settings as options. Require explicit confirmation of every pair before each batch, including reruns. Never substitute defaults.

For reruns, offer the archived inputs or the current suite if the choice is unclear. Verify archived hashes before replay. Disclose missing or reconstructed inputs. Never silently substitute current cases.

Run fresh unless explicitly asked to reuse verified results matching configurations, inputs, fixtures and criteria. Cite reused evidence and original timestamps.

Pin revisions or content hashes before editing. Review third-party code. Use fresh sessions and identical disposable fixtures without secrets or external side effects.

## Isolate and verify every instance

1. Establish a clean control with the pinned Codex build, empty user and Codex homes and an empty workspace outside existing repositories. Inventory only verified runtime built-ins from the fresh system skill directory. Never derive the allowlist from the active profile or accept everything shared by variants.
2. Give each instance private `HOME`, `CODEX_HOME`, config, cache and workspace. Keep global skill directories, inherited plugins, parent project instructions and repository skill paths out of the runner’s filesystem view. Use a disposable container or equivalent read isolation. Verify external skill roots are inaccessible from inside the runner. Changing discovery paths alone cannot prevent direct reads.
3. Allow only the control built-ins for baseline. For each other variant add only its pinned skills. Install the actual plugin via its pinned marketplace in the private profile. Only standalone upstream skills may use loose files. Verify enablement. Restrict marketplace access to installation. Remove staging copies from the runner’s view.
4. Inspect accessible skill roots, workspaces and caches for other revisions, including disabled or shadowed copies. Reject any extra copy, even one absent from the prompt. Compare the exact file inventory and SHA-256 hashes of the installed manifest, skills, scripts and references against the pinned source. A matching version string is insufficient.
5. Before each launch, inspect `codex debug prompt-input` inside that instance with the same environment, working directory, configuration and prompt. Resolve aliases and symlinks. Compare the **entire** visible inventory against the allowlist by qualified name, canonical origin and hash. Normalize only private root prefixes. Reject duplicates, missing entries, shadowed names, outside paths and any extra skill, even if unrelated or never invoked.
6. Block execution on mismatch or unverifiable isolation. Record the expected and observed inventories, accessible roots, revision hashes, read checks and differences. Repair and recheck before launching. Cross-check the actual session’s initial inventory against the preview. Exclude invalid attempts from scores and pruning and rerun affected cases.

Score activation separately. Verify successful reads or injected content against pinned paths and hashes. With complete traces, no activation is a miss on positive prompts and a pass on negative prompts. Incomplete evidence leaves discovery unverified.

## Selected checks

- Baseline and behavioral comparison — Map criteria to instructions. Test every confirmed configuration unaided. When all pass a criterion, remove matching guidance and duplicates without further testing. For evaluation alone recommend cuts. Protect preferences and safeguards. Missing scores never count as passes. For comparisons test remaining criteria with upstream alone and adapted alone.
- Discovery — Use natural prompts without skill names or injected guidance. Score activation independently of behavior.
- Regression — Apply identical criteria to both revisions. Report improvements and regressions.

## Archive the run

Before launching, reserve a new directory under the target’s `evals/runs/` named with UTC start time and a unique suffix. Keep it outside the runner’s view. Freeze inputs before any edits or execution, including uncommitted and generated inputs. Preserve prior runs.

- `cases.md` — Snapshot only selected cases with stable IDs, exact user prompts, expected activation, all grading criteria and fixture links. Keep IDs across edits and reordering. Give new cases new IDs.
- `fixtures/` — Save each clean starting workspace as data, including local instructions, build inputs and pending changes. Use relative paths and preserve file modes when relevant. Include setup steps and seeds. Exclude credentials, private traces and unrelated files. Mark unavailable inputs and replay limitations explicitly.
- `environment.json` — Record scope, pinned revisions or content hashes, Codex and tool versions, requested and actual model/effort pairs, UTC times, installation and isolation evidence, and per-case hashes.
- `results.csv` — Append every attempt including failures. Link session and case IDs, variant, actual configuration, ISO 8601 UTC start and finish, verification status, load evidence, outcomes, observed usage and any replacement ID.
- `report.md` — Link the snapshots and results. Summarize by configuration, explain gaps, skips and cuts. Link this report in the response.

For each ID hash the fixture file bytes with SHA-256. Hash the UTF-8 JSON object containing `prompt`, `expected`, `criteria` and `fixture_sha256` with SHA-256 using sorted keys, literal Unicode and no extra whitespace. Include fixture-specific setup in the hashed input. Compare IDs and hashes to distinguish unchanged, modified, added and removed cases. Treat cases outside a partial run as untested. Compare scores directly only for matching inputs and criteria.
