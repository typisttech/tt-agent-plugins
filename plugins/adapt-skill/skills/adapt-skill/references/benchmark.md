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

Run fresh unless explicitly asked to reuse verified results matching configurations, inputs, fixtures and criteria. Cite reused evidence and original timestamps.

Pin revisions or content hashes before editing. Review third-party code. Use fresh sessions, identical disposable fixtures and unrelated skills, without secrets or external side effects.

## Verify exposure

1. Derive expected names, paths and SHA-256 hashes from pinned manifests, skills and resources.
2. Isolate each variant’s home, CODEX_HOME, cache and workspace, even for identical version numbers. Register the pinned marketplace with `codex plugin marketplace add`. Install with `codex plugin add`. Verify enablement and installed hashes. Only standalone upstream skills may use loose files.
3. Before execution, inspect `codex debug prompt-input` under identical settings. Resolve root aliases. Compare exact qualified names and paths, preserving namespaces like `go:go`. Reject missing, extra, duplicate or shadowed entries. Baselines must expose no target skills.
4. Cross-check the session’s actual initial inventory. Verify successful reads or injected content against pinned paths and hashes, including references. Listing a skill or claiming use cannot establish activation.

Exclude invalid or unverifiable exposure from scores and pruning. Repair and rerun affected sessions. With valid exposure, a complete trace showing no activation counts as a discovery miss on positive prompts and a pass on negative prompts. Incomplete activation evidence leaves discovery unverified.

## Selected checks

- Baseline and behavioral comparison — Map criteria to instructions. Test every confirmed configuration unaided. When all pass a criterion, remove matching guidance and duplicates without further testing. For evaluation alone recommend cuts. Protect preferences and safeguards. Missing scores never count as passes. For comparisons test remaining criteria with upstream alone and adapted alone.
- Discovery — Use natural prompts without skill names or injected guidance. Score activation independently of behavior.
- Regression — Apply identical criteria to both revisions. Report improvements and regressions.

## Evidence

Start a unique Markdown report in the target’s `evals/runs/` using UTC start time and a unique suffix. Update incrementally, including failures. Preserve previous reports.

Record scope, cases, revisions, Codex version, installation method, expected and observed inventories, resolved paths and hashes. Record ISO 8601 UTC start and finish for the batch and each session. Link session IDs to configurations (actual model and reasoning effort), cases, variants, verification status, load evidence, outcomes and observed token counts when available. Document unavailable settings, gaps, invalid attempts and replacement IDs. Exclude secrets and raw traces.

Summarize results by configuration, explain skips and cuts, and link the report.
