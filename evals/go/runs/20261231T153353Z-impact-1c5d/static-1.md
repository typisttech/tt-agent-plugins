# Static checks for Go 0.4.0

Package SHA-256 `6a2ac55bba417f2ca56e995935d22e21ae4985a645aea551edcbc24cab450e07`

Passed quick_validate.py, frontmatter and identity, 63 local links and guide routes, staged and repository catalogs, portable schema and package paths. Repository-only links resolve at the corresponding source revision. The bundle analyzer only recognizes the legacy manifest, so the portable package was checked directly.

## plugin-eval analyze

The Go-only exception in AGENTS.md excludes only the aggregate deferred budget failure from the verdict. Invocation warnings remain visible. Estimates are static.

- trigger_cost_tokens: 50 (moderate)
- invoke_cost_tokens: 641 (heavy)
- deferred_cost_tokens: 3761 (excessive)
- total_tokens: 4452 (excessive)
- [WARN] invoke_cost_tokens-budget-high: invoke_cost_tokens is heavy relative to the current Codex baseline. Evidence: Value: 641 tokens Baseline samples: skills=0, plugins=63 Remediation: Reduce repeated instruction text and move detail into deferred supporting files.
- [FAIL] deferred_cost_tokens-budget-high: deferred_cost_tokens is excessive relative to the current Codex baseline. Evidence: Value: 3761 tokens Baseline samples: skills=0, plugins=63 Remediation: Reduce repeated instruction text and move detail into deferred supporting files.
- [INFO] coverage-artifacts-unavailable: No coverage artifacts were found for this target. Evidence: evals/go/runs/20261231T153353Z-impact-1c5d/installations/1/marketplace/plugins/go/skills/go Remediation: Generate `lcov.info`, `coverage.xml`, or an Istanbul coverage JSON file if you want coverage scoring.
- trigger_cost_tokens: 50 tokens (moderate)
- invoke_cost_tokens: 641 tokens (heavy)
- deferred_cost_tokens: 3761 tokens (excessive)
