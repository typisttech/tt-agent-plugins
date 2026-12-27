---
name: review-go
description: Use when asked to review Go code, diffs or pull requests for defects, compatibility, maintainability and idioms. Skip prose-only changes, general spec review and release administration.
---

Read project rules (`../../references/project.md`). Trace changed behavior into callers and tests. Check the effective Go version per file, including build constraints, before flagging compatibility or suggesting modernization.

Use the checks relevant to the diff.

- Design (`../../references/design.md`) and errors (`../../references/errors.md`) for import boundaries, accidental exports, lost error identity and cleanup failures.
- Concurrency (`../../references/concurrency.md`), HTTP (`../../references/http.md`) and logging (`../../references/logging.md`) for stuck operations, leaked resources and sensitive data.
- [Tests](../../references/testing.md) for missing regression coverage, error assertions and top-level test names. Check library semantics (`../../references/stdlib.md`) for version mismatches and wire changes.

Lead with reproducible defects. Give location, triggering scenario, impact and a focused remedy. Distinguish compatibility risks and maintainability costs from optional idiom suggestions. Respect the requested review format and severity threshold. State verification gaps or that no actionable findings remain. Leave code unchanged for review-only requests.
