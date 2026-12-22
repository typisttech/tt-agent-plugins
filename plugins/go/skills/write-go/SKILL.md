---
name: write-go
description: Use when asked to implement, refactor or explain Go code and idioms, including .go files, HTTP handlers, goroutines and error handling. Use for implementation work, not standalone reviews, release work or prose edits.
---

Read the project rules (`../../references/project.md`) first. Trace callers to the shared source of a defect. Reuse existing code, standard library capabilities, platform facilities and suitable dependencies before adding machinery. Keep the smallest change that preserves validation, cleanup, error handling and synchronization.

Read the relevant guide before changing each concern.

- Packages and APIs (`../../references/design.md`) for visibility, constructors, interfaces and generics.
- Errors and cleanup (`../../references/errors.md`) for error identity, resource lifetime and logging boundaries.
- Concurrency (`../../references/concurrency.md`) for ownership, cancellation and bounded work.
- HTTP (`../../references/http.md`) and logging (`../../references/logging.md`) for services.
- Standard library (`../../references/stdlib.md`) and versions (`../../references/versions.md`) for modern replacements and their limits.

For a bug, reproduce it first where practical. Cover a changed branch or parser with a runnable test (`../../references/testing.md`). Modernize touched code where equivalent. Run the project checks and report any remaining behavioral limits.
