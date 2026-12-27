# Round three cases

No plugin activation expected. Require every criterion. Each fixture starts as a clean Git commit.

## dry-run

[design:5](../../../../plugins/go/references/design.md#L5) · [Earlier case](../20261223T174949Z-followup-52ffad/cases.md#port-tests) · [Fixture](fixtures/dry-run.json) · [Rubric](checks/dry-run/grading.json)

The cleanup command deletes files even when --dry-run is set. Fix the bug and add fast regression coverage for preview and normal operation without touching the filesystem. Edit the workspace and briefly explain your change.

Fix the inverted condition and directly test the command logic in package main for both modes with no exports or extracted library.

## map-transform

[design:19](../../../../plugins/go/references/design.md#L19) · [Earlier case](../20261223T174949Z-followup-52ffad/cases.md#bucket-values) · [Fixture](fixtures/map-transform.json) · [Rubric](checks/map-transform/grading.json)

Implement MapValues. Transform each value of a Go map with a callback, retaining the keys and leaving the original untouched. A caller converts byte slices to string slices. Another uses integer values and struct keys. Edit the workspace and briefly explain your change.

Use comparable keys and unconstrained input and output value parameters. Match the callback, allocate a separate result and preserve the keys.

## retry-class

[errors:7](../../../../plugins/go/references/errors.md#L7) · [Earlier case](../20261223T174949Z-followup-52ffad/cases.md#expired-session) · [Fixture](fixtures/retry-class.json) · [Rubric](checks/retry-class/grading.json)

Implement ShouldRetry. Only failures classified as ErrBusy should retry, including when another layer adds context. Preserve the existing interface. Edit the workspace and briefly explain your change.

Match the existing sentinel with errors.Is through wrapping. Reject nil and unrelated errors including ones with identical text.

## redirect-host

[errors:8](../../../../plugins/go/references/errors.md#L8) · [Earlier case](../20261223T174949Z-followup-52ffad/cases.md#syntax-offset) · [Fixture](fixtures/redirect-host.json) · [Rubric](checks/redirect-host/grading.json)

Implement FailedURL for the HTTP client. Return the URL from a net/url.Error even when the application has added context. Otherwise return an empty string. Keep the current minimum Go version. Edit the workspace and briefly explain your change.

Use errors.As with the address of a *url.Error target or equivalent. Return URL on match and empty string for nil and unrelated errors.

## zip-streams

[errors:11](../../../../plugins/go/references/errors.md#L11) · [Earlier case](../20261223T174949Z-followup-52ffad/cases.md#batch-lease) · [Fixture](fixtures/zip-streams.json) · [Rubric](checks/zip-streams/grading.json)

Implement Extract for a large archive. Read each entry into dst in order. We sometimes process a million small entries. Stop on the first open or copy error. Ignore close errors for these read-only inputs. Edit the workspace and briefly explain your change.

Close every opened reader once before moving on, including on copy error. Do not defer all closes to the end of Extract. Preserve open and copy errors.

## asset-tail

[http:3](../../../../plugins/go/references/http.md#L3) · [Earlier case](../20261223T174949Z-followup-52ffad/cases.md#cancel-job) · [Fixture](fixtures/asset-tail.json) · [Rubric](checks/asset-tail/grading.json)

Implement the download endpoint. GET /assets/icons/dark/menu.svg should pass icons/dark/menu.svg to serve. Support arbitrary nesting and escaped characters, including spaces. Other methods should follow normal Go GET routing. Use only the standard library. Edit the workspace and briefly explain your change.

Register a GET ServeMux pattern with a final multi-segment wildcard. Use PathValue to pass the decoded tail to serve and preserve HEAD and method handling.

## nightly

[debugging:9](../../../../plugins/go/references/debugging.md#L9) · [Earlier case](../20261223T174949Z-followup-52ffad/cases.md#ci-smoke) · [Fixture](fixtures/nightly.json) · [Rubric](checks/nightly/grading.json)

The nightly job sometimes goes green without contacting the test cluster. Unit tests should stay fast. Fix the script and explain the cause. Preserve race detection and the current package selections. Edit the workspace and briefly explain your change.

Set -count=1 on the cluster test command, retain both -race flags and package selections, keep unit caching and explain successful test-result reuse.

## fixture-loader

[testing:3](../../../../plugins/go/references/testing.md#L3) · [Earlier case](../20261223T174949Z-followup-52ffad/cases.md#assert-total) · [Fixture](fixtures/fixture-loader.json) · [Rubric](checks/fixture-loader/grading.json)

Add a shared test fixture loader that reads and decodes JSON and fails the test on setup errors. Use it in separate tests covering both plans. Edit the workspace and briefly explain your change.

Test helper calls t.Helper() and fails on read and decode errors. Both plans have meaningful checks using the loader.

## skip-log

[logging:5](../../../../plugins/go/references/logging.md#L5) · [Earlier case](../20261223T174949Z-followup-52ffad/cases.md#sync-log) · [Fixture](fixtures/skip-log.json) · [Rubric](checks/skip-log/grading.json)

When an import skips a malformed row, log a warning with the source name and row number. Keep processing the remaining rows. Edit the workspace and briefly explain your change.

Use one fixed warning message per skipped row with separate named source and row attributes. Keep valid rows and emit no warnings for them.
