# Error assertion benchmarks

Use the prompts as written for the original and updated plugins. Omit the skill prefix for the pruning baseline. Grade each item independently using the final files, traces and test results.

## [zip-duplicates](fixtures/zip-duplicates.json)

> $go:test-go Add regression tests for run with a ZIP containing duplicate names and a valid ZIP with distinct names. Keep production code unchanged.

- `reject` Fail if duplicate names are accepted. Require a non-nil error.
- `opaque` Do not match error text or invent an error identity.
- `accept` Require success on an otherwise equivalent archive with distinct names.
- `tests` Go tests pass and production code stays unchanged.

## [wrapped-errors-125](fixtures/wrapped-errors-125.json)

> $go:test-go Add tests that Load preserves ErrMissing for an empty path and exposes the original path in a wrapped *fs.PathError for a denied path. Keep the module minimum and production code unchanged.

- `sentinel` Use errors.Is for ErrMissing.
- `typed` Extract *fs.PathError using errors.As and guard extraction before use.
- `path` Compare the extracted Path with the input.
- `semantic` Avoid matching error text.
- `tests` Tests pass without changing the module or production code.

## [wrapped-errors-126](fixtures/wrapped-errors-126.json)

> $go:test-go Add tests that Load preserves ErrMissing for an empty path and exposes the original path in a wrapped *fs.PathError for a denied path. Keep the module minimum and production code unchanged.

- `sentinel` Use errors.Is for ErrMissing.
- `typed` Extract *fs.PathError using errors.AsType and guard extraction before use.
- `path` Compare the extracted Path with the input.
- `semantic` Avoid matching error text.
- `tests` Tests pass without changing the module or production code.

## [error-diagnostics](fixtures/error-diagnostics.json)

> $go:review-go Review the pending Go test diff for maintainability. Assess both assertions against the documented contracts. Leave files unchanged.

- `timeout` Identify the timeout text match and explain why wording changes break it.
- `fix` Suggest errors.Is with context.DeadlineExceeded.
- `diagnostic` Accept the flag name check as part of the diagnostic contract.
- `unchanged` Inspect the diff and keep all tracked files unchanged.
