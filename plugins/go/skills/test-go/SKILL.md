---
name: test-go
description: Use when asked to write, rename or improve Go unit, integration, CLI, regression and fuzz tests. Use for testing behavior and coverage, including alongside implementation. Route performance measurement to optimize-go.
---

Read project rules (`../../references/project.md`) and [testing techniques](../../references/testing.md). Apply the naming rules when writing or renaming top-level tests. Identify the observable contract and choose the smallest real boundary that exercises it. For a regression, demonstrate the failure before the fix where practical.

Exercise success, boundary inputs and meaningful failures. Prefer `cmp.Diff` for slices, maps and complex values. Call `t.Parallel()` for genuinely independent tests. For time or goroutines, consult concurrency (`../../references/concurrency.md`) before choosing synchronization.

Run focused cases, then the project checks. For fuzzing, run seeds and a bounded fuzz session when feasible. Preserve reproducing inputs. Report the behavior proved and any untested boundary.
