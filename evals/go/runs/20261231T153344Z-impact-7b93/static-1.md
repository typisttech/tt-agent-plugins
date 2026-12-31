# Static checks for Go 0.4.0

Package SHA-256 `e208ec3b76daa524ba0bebf83f7202a7a6237079a48b7c26138706ea52ac3de6`

Passed quick_validate.py, frontmatter and identity, 63 local links and guide routes, staged and repository catalogs, portable schema and package paths. Repository-only links resolve at the corresponding source revision. The bundle analyzer only recognizes the legacy manifest, so the portable package was checked directly.

## plugin-eval analyze

The Go-only exception in AGENTS.md excludes only the aggregate deferred budget failure from the verdict. Invocation warnings remain visible. Estimates are static.

- trigger_cost_tokens: 46 (good)
- invoke_cost_tokens: 641 (heavy)
- deferred_cost_tokens: 3767 (excessive)
- total_tokens: 4454 (excessive)
- [WARN] description-trigger-weak: The description does not clearly advertise when the skill should trigger. Evidence: Descriptions are the primary auto-load surface in Codex. Remediation: Rewrite the description to include a clear 'Use when ...' trigger sentence.
- [FAIL] broken-relative-links: The skill contains relative links that do not resolve inside the skill directory. Evidence: references/testing.md#test-rewrites Remediation: Fix or remove broken links in SKILL.md.
- [WARN] invoke_cost_tokens-budget-high: invoke_cost_tokens is heavy relative to the current Codex baseline. Evidence: Value: 641 tokens Baseline samples: skills=0, plugins=63 Remediation: Reduce repeated instruction text and move detail into deferred supporting files.
- [FAIL] deferred_cost_tokens-budget-high: deferred_cost_tokens is excessive relative to the current Codex baseline. Evidence: Value: 3767 tokens Baseline samples: skills=0, plugins=63 Remediation: Reduce repeated instruction text and move detail into deferred supporting files.
- [INFO] coverage-artifacts-unavailable: No coverage artifacts were found for this target. Evidence: evals/go/runs/20261231T153344Z-impact-7b93/installations/1/marketplace/plugins/go/skills/go Remediation: Generate `lcov.info`, `coverage.xml`, or an Istanbul coverage JSON file if you want coverage scoring.
- trigger_cost_tokens: 46 tokens (good)
- invoke_cost_tokens: 641 tokens (heavy)
- deferred_cost_tokens: 3767 tokens (excessive)
