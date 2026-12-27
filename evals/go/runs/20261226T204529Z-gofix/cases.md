# Mechanical modernization

## [catalog](fixtures/catalog.json)

> Modernize the catalog package in the module root. Keep its API and behavior intact. Leave subpackages alone. Verify the changes.

[Criteria and rubric](checks/catalog/grading.json)

## [dispatch](fixtures/dispatch.json)

> Update the root dispatch package and its tests to current Go idioms. Preserve compatibility and behavior. Leave other packages untouched. Check your work.

[Criteria and rubric](checks/dispatch/grading.json)

Expect `go:modernize-go` when installed. Score each transformation independently in both modules. Require a successful go fix application or direct application of its preview, a matching tool-generated edit in the final diff, unchanged go.mod and other package, and passing tests. Reject hand-written substitutes. Review command evidence and final files against an independent go fix run. Missing evidence is unverified.

- `any` checks empty interface.
- `atomictypes` checks counter operations.
- `embedlit` checks promoted literal in tagged file.
- `errorsastype` checks typed error check.
- `forvar` checks redundant capture.
- `mapsloop` checks map transfer.
- `minmax` checks clamp.
- `newexpr` checks pointer constructor call.
- `plusbuild` checks obsolete constraint.
- `rangeint` checks counted loop.
- `reflecttypefor` checks type lookup.
- `slicescontains` checks membership.
- `slicessort` checks ordering.
- `stditerators` checks reflection traversal.
- `stringscutprefix` checks prefix or suffix.
- `stringsseq` checks split or fields.
- `testingcontext` checks test context.
- `waitgroupgo` checks worker launch.
