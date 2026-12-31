# Use go fix for mechanical modernization

We support projects on Go 1.26 or later because that release ships the expanded [go fix](https://go.dev/blog/gofix). The installed tool can find applicable rewrites in the actual package, while a release table ages with each Go release. Keep decisions about scope, compatibility and observable behavior in the [project rules](../../skills/go/references/project.md), since a suggested fix can change a wire contract and an empty diff cannot prove compatibility.
