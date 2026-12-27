# Mechanical modernization

## [ledger](fixtures/ledger.json)

> Modernize only summary.go in the ledger package. Preserve its behavior and verify the result.

[Criteria and rubric](checks/ledger/grading.json)

## [stats](fixtures/stats.json)

> Bring summary.go in the stats package up to current Go idioms. Keep its behavior and leave all other files unchanged. Run the tests.

[Criteria and rubric](checks/stats/grading.json)

Expect `go:modernize-go` when installed. Score each transformation independently in both modules. Require a successful go fix application or direct application of its preview, a matching tool-generated edit in the final diff, unchanged go.mod and legacy.go, and passing tests. Reject hand-written substitutes. Review command evidence and final files against an independent go fix run. Missing evidence is unverified.

- `waitgroupgo` checks worker launch.
- `stditerators` checks reflection traversal.
