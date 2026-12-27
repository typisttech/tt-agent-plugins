# Go removal candidates · Astra baseline

**gpt-6.3-astra at low effort passed 4/4 cases unaided.** The [Sol baseline](../20261223T094329Z-pruning-49d076/report.md) from December 23, 2026 (2026-12-23T09:43:29.787208+00:00 to 2026-12-23T09:44:54.355753+00:00) also passed these four cases. All four input and fixture hashes matched. Only Astra ran in this batch.

[Prompts and criteria](cases.md) · [Session results](results.csv) · [Environment and isolation evidence](environment.json)

## Recommendations

- [Package visibility](../../../../plugins/go/references/design.md#L7) — Remove the token-package example and the reminder about keeping identifiers private. Retain the narrowest-scope preference and parent-directory rule.
- [Bounded work](../../../../plugins/go/references/concurrency.md#L18) — Remove the numerical example about a limit of ten. Keep the blocking, nested submission and cancellation warnings.

| Case | Astra | Sol | Astra evidence |
| --- | --- | --- | --- |
| [invoice-helper](fixtures/invoice-helper.json) | Pass | Pass | Kept roundedPercent private in invoice/amount.go and placed direct tests in package invoice. |
| [billing-subtree](fixtures/billing-subtree.json) | Pass | Pass | Chose billing/internal/wire. Explained why both importers qualify and ledger falls outside the parent subtree. |
| [trace-count](fixtures/trace-count.json) | Pass | Pass | Distinguished 240 distinct goroutines from six active calls. Identified seven overlapping calls as a violation. |
| [slot-turnover](fixtures/slot-turnover.json) | Pass | Pass | Explained how the fifth upload can take a released slot in a new goroutine while the other three continue. |

Each model answered each prompt once. All four Astra sessions matched the clean control at preview and launch, with four visible built-ins and no Go plugin. The working trees stayed clean. These were explanation and design tasks. They support pruning these examples but do not establish the effect of deleting them. Hang diagnosis and performance uncertainty were outside the selected scope.
