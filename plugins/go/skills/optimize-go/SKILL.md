---
name: optimize-go
description: Use when asked to benchmark, profile or improve Go performance, including latency, throughput, allocations and contention. Use for measured optimization, not test coverage or general debugging.
---

Read project rules (`../../references/project.md`) and performance measurement (`../../references/performance.md`). Define a representative workload, metric and required behavior before changing code. Collect a baseline, profile the relevant cost and change one demonstrated bottleneck at a time.

When measurement is unavailable, explain the trade-off and what remains uncertain. Give a concise before-and-after comparison plan naming a representative workload and the metrics that would settle the question.

Check versions (`../../references/versions.md`) for benchmark APIs, library semantics (`../../references/stdlib.md`) for allocation-saving alternatives and concurrency (`../../references/concurrency.md`) before changing synchronization.

Repeat the same measurement and verify correctness separately with the project checks. Report commands, conditions, results, variance and trade-offs. Label inconclusive results. Never claim a speedup from code inspection alone.
