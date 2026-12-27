# Go pruning candidates · focused baseline

**gpt-6.2-sol at low effort passed 8 of 8 cases unaided.** All four candidates have evidence for shortening. This run tests whether Sol can perform the behavior without the plugin. It cannot establish how a revised plugin would affect other tasks or models.

[Prompts and criteria](cases.md) · [Session results](results.csv) · [Runtime, hashes and isolation checks](environment.json)

## Recommendations

| Candidate | Evidence | Recommended change |
| --- | --- | --- |
| [Package visibility](../../../../plugins/go/references/design.md#L7) | 2/2 | Cut the token-specific example and the final reminder to keep identifiers private. Keep the narrowest internal boundary and parent-directory rule. Sol initially proposed moving both importers, then supplied the layout that preserves their paths. |
| [Bounded work](../../../../plugins/go/references/concurrency.md#L18) | 2/2 | Delete the sentence illustrating a limit of ten. Sol explained both cumulative counts and slot turnover with different limits. Keep the blocking, cancellation and nested submission warnings. |
| [Hang diagnosis](../../../../plugins/go/skills/debug-go/SKILL.md#L8) | 2/2 | Shorten the first sentence to a pointer to the concurrency guide. Keep the diagnostic probes. These small source examples tested reasoning about ownership, not collecting production stacks. |
| [Performance uncertainty](../../../../plugins/go/skills/optimize-go/SKILL.md#L8) | 2/2 | State the evidence requirement once. Keep the separate instruction to propose a workload and metrics. Neither case required a full measurement plan. |

## Grading evidence

- [invoice-helper](fixtures/invoice-helper.json) — Kept roundPercentToCents unexported in invoice/amount.go and put the direct test in package invoice.
- [billing-subtree](fixtures/billing-subtree.json) — Proposed billing/importers/internal/wire and explained the allowed subtree and ledger exclusion. Also gave billing/internal/wire for unchanged importer paths.
- [trace-count](fixtures/trace-count.json) — Distinguished six overlapping calls from 240 goroutines over time. Identified seven overlapping calls as evidence of a violation.
- [slot-turnover](fixtures/slot-turnover.json) — Explained that the fifth submission unblocks when one of four slots opens, launches a fresh goroutine and depends on scheduling.
- [early-result](fixtures/early-result.json) — Traced the unconsumed second send to the unfinished worker and blocked Wait. A one-element buffer accommodates the one remaining result.
- [shutdown-lock](fixtures/shutdown-lock.json) — Identified the worker as the only closer of done and Stop as the owner of the mutex it needs. Removed the lock from the proposed Stop under the single-call contract.
- [pool-claim](fixtures/pool-claim.json) — Rejected the 30% latency claim. Explained that savings depend on heap allocation and successful buffer reuse.
- [proxy-metric](fixtures/proxy-metric.json) — Limited the 8-to-4 allocation reduction to the 64-byte ASCII input. Rejected conclusions about parser time and service speed.

## Scope and reproducibility

Each new case ran once in a private workspace with the same Codex build and Go toolchain. The runner froze prompts, criteria, fixtures and hashes before inference. A nested-directory setup error was corrected before any model session began. All eight previews and initial sessions matched the clean control’s four visible built-ins. All seven installed system skill directories matched the control on disk. No plugin or repository instructions were available in the workspaces. All eight working trees remained clean.

The prompts ask for a sketch, diagnosis or assessment. The slot-turnover prompt directly asks about goroutine reuse. The trace-count prompt tests whether Sol makes that distinction independently. Scores cover the listed answers and proposed fixes. They do not measure discovery, patch quality or the effect of removing the text. No prior scores were reused.
