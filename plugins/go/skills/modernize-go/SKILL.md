---
name: modernize-go
description: Use when asked to update existing Go code to current idioms, replace outdated APIs, run go fix or assess version compatibility. Use for intentional modernization, not routine implementation or release publishing.
---

Read project rules (`../../references/project.md`), version limits (`../../references/versions.md`) and library semantics (`../../references/stdlib.md`). Map modules, build constraints and target packages. Keep the declared minimum unless the user approves a change.

On Go 1.26+ preview `go fix -diff` on the selected packages. A nonempty diff gives a nonzero exit status. Inspect diagnostics and apply only relevant fixes. Preserve unrelated edits and generated files. On older toolchains use targeted edits.

Check loop captures and timer behavior against concurrency (`../../references/concurrency.md`), test migrations against testing (`../../references/testing.md`) and error contracts against errors (`../../references/errors.md`). Preserve wire formats, nil semantics and public APIs. Run the project checks and summarize applied changes and anything deferred for compatibility.
