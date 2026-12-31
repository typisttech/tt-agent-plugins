# Go

Typist Tech’s Go engineering conventions for Codex. After [adding the marketplace](../../README.md), install the plugin and start a new session.

```sh
codex plugin add go@tt-agent-plugins
```

Ask in ordinary language or invoke [`$go:go`](skills/go/SKILL.md). Version 0.3.0 [combines seven workflows in one skill](docs/adr/0002-one-go-skill.md). Replace former skill invocations with `$go:go` and describe the task. Combine workflows in one request, such as fixing a shutdown race and adding a regression test.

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

The skill starts with [project rules](references/project.md) for dependency approval, compatibility and verification. For Go 1.26 and later, it uses [go fix](https://go.dev/blog/gofix) for mechanical modernization and checks [library behavior](references/stdlib.md) before accepting changes. See the [decision](docs/adr/0001-go-fix.md). Keep the plugin together when installing. The skill depends on the plugin’s references directory.

The guides favor narrow [package visibility](references/design.md), deliberate [error contracts](references/errors.md) and explicit [goroutine lifetimes](references/concurrency.md). Service work draws on [HTTP](references/http.md) and [logging](references/logging.md). Use [testing](references/testing.md), [diagnostics](references/debugging.md) and [measurement](references/performance.md) for verification and investigation.

See [evaluation cases](../../evals/go/cases.md) and [sources and changes](SOURCES.md).

## Benchmark history

- [December 22–23, 2026 — Baseline, upstream and adapted skills](../../evals/go/runs/20261222T225639Z-full/report.md)
- [December 23, 2026 — Regression check for five affected cases](../../evals/go/runs/20261223T041808Z-regression/report.md)
- [December 26, 2026. Package and single-file `go fix` checks](../../evals/go/runs/20261226T205017Z-gofix-final/report.md)
- [December 27, 2026. Go test naming baseline](../../evals/go/runs/20261227T182040Z-names-5946/report.md) and [comparison of example counts](../../evals/go/runs/20261227T182913Z-name-examples-5946/report.md)
