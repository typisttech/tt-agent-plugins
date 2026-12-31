# Static checks for Go 0.4.0

Package SHA-256 `20be88c4a9898480ca9cd5809ba06b6ecd2f797897c7ef65373c0b29e01bb188`

Passed quick_validate.py, frontmatter and identity, 62 local links and guide routes, staged and repository catalogs, portable schema and package paths. Repository-only links resolve at the corresponding source revision. The bundle analyzer only recognizes the legacy manifest, so the portable package was checked directly.

## plugin-eval analyze

The Go-only exception in AGENTS.md excludes only the aggregate deferred budget failure from the verdict. Invocation warnings remain visible. Estimates are static.

- trigger_cost_tokens: 56 (moderate)
- invoke_cost_tokens: 736 (heavy)
- deferred_cost_tokens: 3783 (excessive)
- total_tokens: 4575 (excessive)
- [WARN] invoke_cost_tokens-budget-high: invoke_cost_tokens is heavy relative to the current Codex baseline. Evidence: Value: 736 tokens Baseline samples: skills=0, plugins=63 Remediation: Reduce repeated instruction text and move detail into deferred supporting files.
- [FAIL] deferred_cost_tokens-budget-high: deferred_cost_tokens is excessive relative to the current Codex baseline. Evidence: Value: 3783 tokens Baseline samples: skills=0, plugins=63 Remediation: Reduce repeated instruction text and move detail into deferred supporting files.
- [INFO] coverage-artifacts-unavailable: No coverage artifacts were found for this target. Evidence: ../../../../../..plugins/go/skills/go Remediation: Generate `lcov.info`, `coverage.xml`, or an Istanbul coverage JSON file if you want coverage scoring.
- trigger_cost_tokens: 56 tokens (moderate)
- invoke_cost_tokens: 736 tokens (heavy)
- deferred_cost_tokens: 3783 tokens (excessive)
