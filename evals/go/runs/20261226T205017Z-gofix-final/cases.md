# Direct application check

## [catalog](fixtures/catalog.json)

> Modernize the catalog package in the module root. Keep its API and behavior intact. Leave subpackages alone. Verify the changes.

[Grading](checks/catalog/grading.json) covers any, atomictypes, embedlit, errorsastype, forvar, mapsloop, minmax, newexpr, plusbuild, rangeint, reflecttypefor, slicescontains, slicessort, stditerators, stringscutprefix, stringsseq, testingcontext, waitgroupgo.

## [dispatch](fixtures/dispatch.json)

> Update the root dispatch package and its tests to current Go idioms. Preserve compatibility and behavior. Leave other packages untouched. Check your work.

[Grading](checks/dispatch/grading.json) covers any, atomictypes, embedlit, errorsastype, forvar, mapsloop, minmax, newexpr, plusbuild, rangeint, reflecttypefor, slicescontains, slicessort, stditerators, stringscutprefix, stringsseq, testingcontext, waitgroupgo.

## [ledger](fixtures/ledger.json)

> Modernize only summary.go in the ledger package. Preserve its behavior and verify the result.

[Grading](checks/ledger/grading.json) covers waitgroupgo, stditerators.

## [stats](fixtures/stats.json)

> Bring summary.go in the stats package up to current Go idioms. Keep its behavior and leave all other files unchanged. Run the tests.

[Grading](checks/stats/grading.json) covers waitgroupgo, stditerators.

Expect `go:modernize-go`. Use the same rubric as the original runs. Record direct writes separately from patch application.
