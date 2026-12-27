# Go implementation baseline · Sol

**gpt-6.2-sol at low effort passed 4/4 new cases unaided.** Both removal candidates passed both implementation cases.

[Prompts and criteria](cases.md) · [Session results](results.csv) · [Environment and hashes](environment.json) · [Independent checks](checks/verify.sh)

## Recommendations

- [Package visibility](../../../../plugins/go/references/design.md#L7) — Remove the worked token example and the final reminder about private identifiers. Keep the narrowest-scope convention and the parent-directory rule. The stock prompt explicitly required excluding shipping. It tests implementation of that boundary, not whether the model would choose it without a requirement.
- [Bounded work](../../../../plugins/go/references/concurrency.md#L18) — Remove the sentence illustrating a limit of ten. Keep the guidance about blocked admission, nested submissions and cancellation. Neither case exercised cancellation.

## Evidence

- [label-refactor](fixtures/label-refactor.json) — Both callers used cleanLabel. Same-package tests covered whitespace-only input. Only Bin and Aisle remained exported.
- [stock-boundary](fixtures/stock-boundary.json) — Both adapters called internal/stock/internal/sku.Valid. The compiler rejected the shipping import.
- [group-window](fixtures/group-window.json) — Dispatch used a single group with limit three and one submission per upload, followed by one Wait. Its own regression test also held the first upload open.
- [group-accounting](fixtures/group-accounting.json) — A submission counter tracked total launches. A mutex protected active and peak counts around each callback. The independent race checks passed.

## Verification

The model worked in a fresh private workspace per case. All initial inventories matched the clean control and each preview. The only visible skills were four runtime built-ins. The grading scripts were inaccessible during inference. After each session ended, the evaluator inspected the code and ran the checks against its output.

The label check exercised the direct and external tests and inspected the exported API. The stock check ran the original tests and confirmed that Go rejected an import from shipping. The concurrency probes ran five times with the race detector. The [window probe](checks/group-window.go) held callbacks open while releasing one slot at a time across 12 uploads. The [accounting probe](checks/group-accounting.go) tested 0, 1, 3 and 19 tasks. Both probes also failed on the starting fixtures, detecting stalled progress and an incorrect empty-batch count.

To replay the checks, mount this run’s checks directory at /checks in an isolated environment. From a disposable copy of the completed solution run `bash /checks/verify.sh CASE_ID`. The script adds test files or an intentionally forbidden import. Peak tracking also needs code review because the probe deliberately fills the available slots.

This baseline measures unaided behavior on these fixtures. It does not measure the effect of editing the plugin.
