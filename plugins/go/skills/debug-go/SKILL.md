---
name: debug-go
description: Use when asked to diagnose Go build failures, unexpected behavior, flaky tests, data races, deadlocks and goroutine leaks. Use for root-cause investigation, not routine performance tuning.
---

Read project rules (`../../references/project.md`) and choose a probe from diagnostics (`../../references/debugging.md`). Capture the exact failure, build context and smallest reproducer. Verify the compiled files and execution path before blaming caches.

For hangs, trace each blocked operation to the owner that can release it using concurrency (`../../references/concurrency.md`). For intermittent failures, reproduce before editing when practical, save the failing shuffle seed and isolate shared state (`../../references/testing.md`). If concurrent access could explain the failure, run the reproducer with `-race` before editing. For compatibility failures reproduce with the minimum toolchain and relevant build tags.

Test one explanation at a time. Separate evidence from hypotheses. For diagnosis only, report the cause, reproducer and smallest remedy. When fixing, cover the original failure, rerun the reproducer and complete the project checks.
