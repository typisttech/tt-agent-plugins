# Use go fix for mechanical modernization

We support projects on Go 1.26 or later because that release ships the expanded [go fix](https://go.dev/blog/gofix). The installed tool can find applicable rewrites in the actual package, while a release table ages with each Go release. The [project rules](../../skills/go/references/project.md) set the compatibility floor. The [modernization guide](../../skills/go/references/modernize.md) limits the scope of fixes and requires behavioral checks because a suggested fix can change a wire contract and an empty diff cannot prove compatibility.
