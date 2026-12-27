# Go

Typist Tech’s Go engineering conventions for Codex. After [adding the marketplace](../../README.md), install the plugin and start a new session.

```sh
codex plugin add go@tt-agent-plugins
```

Ask for the task in ordinary language or name a skill directly.

| Skill | Example request |
| --- | --- |
| [write-go](skills/write-go/SKILL.md) | Add a cancellation-aware batch importer. |
| [design-go](skills/design-go/SKILL.md) | Design a Go API for the importer and show what a caller sees. |
| [review-go](skills/review-go/SKILL.md) | Review this Go diff for compatibility risks. |
| [test-go](skills/test-go/SKILL.md) | Add parallel subtests and CLI integration coverage. |
| [debug-go](skills/debug-go/SKILL.md) | Find why this goroutine blocks during shutdown. |
| [optimize-go](skills/optimize-go/SKILL.md) | Measure and reduce allocations in the parser. |
| [modernize-go](skills/modernize-go/SKILL.md) | Update this package to current idioms within its declared Go version. |

## Shared guidance

All skills start with [project rules](references/project.md) for dependency approval, compatibility and verification. For Go 1.26 and later, they use [go fix](https://go.dev/blog/gofix) for mechanical modernization and check [library behavior](references/stdlib.md) before accepting changes. See the [decision](docs/adr/0001-go-fix.md). Keep the plugin together when installing. Individual skill directories depend on the sibling references directory.

The guides favor narrow [package visibility](references/design.md), deliberate [error contracts](references/errors.md) and explicit [goroutine lifetimes](references/concurrency.md). Service work draws on [HTTP](references/http.md) and [logging](references/logging.md). Use [testing](references/testing.md), [diagnostics](references/debugging.md) and [measurement](references/performance.md) for verification and investigation.

See [evaluation cases](../../evals/go/cases.md) and [sources and changes](SOURCES.md).

## Benchmark history

- [December 22–23, 2026 — Baseline, upstream and adapted skills](../../evals/go/runs/20261222T225639Z-full/report.md)
- [December 23, 2026 — Regression check for five affected cases](../../evals/go/runs/20261223T041808Z-regression/report.md)
- [December 26, 2026. Package and single-file `go fix` checks](../../evals/go/runs/20261226T205017Z-gofix-final/report.md)
- [December 27, 2026. Go test naming baseline](../../evals/go/runs/20261227T182040Z-names-5946/report.md) and [comparison of example counts](../../evals/go/runs/20261227T182913Z-name-examples-5946/report.md)
