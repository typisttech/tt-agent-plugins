# Go

Typist Tech’s Go engineering conventions for Codex. After [adding the marketplace](../../README.md), install the plugin and start a new session.

```sh
codex plugin add go@tt-agent-plugins
```

Ask in ordinary language or invoke [`$go:go`](skills/go/SKILL.md). You can [combine workflows](docs/adr/0002-one-go-skill.md) in one request, such as fixing a shutdown race and adding a regression test.

| Workflow | Example request |
| --- | --- |
| [Write](skills/go/SKILL.md#write) | Add a cancellation-aware batch importer. |
| [Design](skills/go/SKILL.md#design) | Design a Go API for the importer and show what a caller sees. |
| [Review](skills/go/SKILL.md#review) | Review this Go diff for compatibility risks. |
| [Test](skills/go/SKILL.md#test) | Add parallel subtests and CLI integration coverage. |
| [Debug](skills/go/SKILL.md#debug) | Find why this goroutine blocks during shutdown. |
| [Optimize](skills/go/SKILL.md#optimize) | Measure and reduce allocations in the parser. |
| [Modernize](skills/go/SKILL.md#modernize) | Update this package to current idioms within its declared Go version. |

## Shared guidance

The skill starts with [project rules](skills/go/references/project.md) for compatibility and verification. Consult [dependencies](skills/go/references/dependencies.md) before selecting or changing modules. For Go 1.26 and later, the skill uses [go fix](https://go.dev/blog/gofix) for [mechanical modernization](skills/go/references/modernize.md) and checks [library behavior](skills/go/references/stdlib.md) before accepting changes. See the [decision](docs/adr/0001-go-fix.md).

The guides favor narrow [package visibility](skills/go/references/design.md), deliberate [error contracts](skills/go/references/errors.md) and explicit [goroutine lifetimes](skills/go/references/concurrency.md). Service work draws on [HTTP](skills/go/references/http.md) and [logging](skills/go/references/logging.md). Use [testing](skills/go/references/testing.md), [diagnostics](skills/go/references/debugging.md) and [measurement](skills/go/references/performance.md) for verification and investigation.

Use [variable names](skills/go/references/design.md#variable-names) that suit their scope. When writing or reviewing [test rewrites](skills/go/references/testing.md#test-rewrites), show which assertion catches a representative regression.

See [evaluation cases](../../evals/go/cases.md) and [sources and changes](SOURCES.md).

## Reference budget exception

For `go:go` only, retain the raw `deferred_cost_tokens-budget-high` finding in validation reports and exclude it from the verdict. All other checks still apply, including the invocation budget.

The analyzer sums every reference. The skill always reads project rules and selects other guides by task. The references total an estimated 3,769 tokens in 0.4.0, down from 5,438 in 0.3.0 and above the default limit of 1,200. These figures describe the full reference library. Actual usage depends on which guides a task needs.

## Benchmark history

- [December 22–23, 2026 — Baseline, upstream and adapted skills](../../evals/go/runs/20261222T225639Z-full/report.md)
- [December 23, 2026 — Regression check for five affected cases](../../evals/go/runs/20261223T041808Z-regression/report.md)
- [December 26, 2026. Package and single-file `go fix` checks](../../evals/go/runs/20261226T205017Z-gofix-final/report.md)
- [December 27, 2026. Go test naming baseline](../../evals/go/runs/20261227T182040Z-names-5946/report.md) and [comparison of example counts](../../evals/go/runs/20261227T182913Z-name-examples-5946/report.md)
- [December 31, 2026. Pruning decisions](../../evals/go/runs/20261231T152529Z-prune-e851/decisions.md), [impact](../../evals/go/runs/20261231T153353Z-impact-1c5d/report.md) and [version comparison](../../evals/go/runs/20261231T155034Z-compare-3002/report.md)
