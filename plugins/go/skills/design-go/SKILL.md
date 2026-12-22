---
name: design-go
description: Use when asked to design Go package boundaries, public APIs, interfaces, constructors, configuration and dependency choices. Use for Go design decisions and trade-offs, not general document review.
---

Read project rules (`../../references/project.md`) and package and API design (`../../references/design.md`). Identify actual callers, state owners, import direction and which behaviors must remain compatible.

Start with a concrete call site. Show the smallest viable package layout, exported signatures and an example of constructing and using the API. Justify new public surface, dependencies and abstractions against that example. Show where state, locks, cleanup and tests belong.

For applicable contracts consult errors (`../../references/errors.md`), concurrency (`../../references/concurrency.md`), standard library (`../../references/stdlib.md`) and version limits (`../../references/versions.md`). Stress-test the design against a second instance, a failed initialization and a caller outside the package. Explain consequential trade-offs. For a design-only request, leave code unchanged.
