---
name: modernize-go
description: Use when asked to update existing Go code to current idioms, replace outdated APIs, run go fix or assess version compatibility. Use for intentional modernization, not routine implementation or release publishing.
---

Identify the target packages, modules and build constraints. Follow the [project rules](../../references/project.md) to preview and apply `go fix` within that scope. For an assessment only, leave files unchanged.

Check affected contracts in [standard library choices](../../references/stdlib.md), [concurrency](../../references/concurrency.md), [tests](../../references/testing.md) and [errors](../../references/errors.md). Run the project checks. Report what changed and why you deferred any fixes.
