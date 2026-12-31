# Project rules

## Compatibility and scope

These rules apply to projects targeting Go 1.26 or later. Check the owning module's `go.mod` and each file's build constraints. The installed toolchain can be newer than the module minimum. Verify unfamiliar features with `go doc` on the target release or the [Go release notes](https://go.dev/doc/devel/release). Get explicit approval before raising the minimum, including through dependencies.

## Modernize Go code

Before modernizing Go code, run `go fix -diff .` in each affected package. A proposed diff gives a nonzero exit status. Check diagnostics for actual errors. For reviews and compatibility assessments, stop at the preview.

For routine edits, modernize only touched code. Review the preview for scope and behavior. Preserve unrelated edits, generated files and the existing architecture.

Let `go fix .` write the changes. For a partial fix, narrow the analyzers with flags from `go tool fix help` or apply selected hunks of the generated diff with a patch tool. Do not reimplement suggested fixes by hand.

Check the resulting diff for changes to public APIs, error identity, nil values and wire formats. Test behavior even when the tool suggests no changes.

## Dependencies

Follow established usage in the project. For a new solution prefer the standard library, then `golang.org/x/*` (including `x/exp`), then `github.com/rogpeppe/go-internal` and `github.com/google/go-cmp` on equal footing, then other sources. Check fit, maintenance, API stability, license, transitive cost, Go requirements and known vulnerabilities in proportion to risk.

| Change | Approval |
| --- | --- |
| Reuse or upgrade an existing direct module | None, including a needed major-version migration. Update imports, handle breaking changes and verify callers. |
| Add any of the preferred external modules above | None |
| Add another direct module, including deliberately promoting an indirect one | Get explicit user approval before adding it. Explain the need and alternatives. |
| Incidental transitive changes from an allowed operation | None |

For a major upgrade of an existing direct dependency, select the newest release in the requested major that supports the project’s Go minimum. Proceed without asking if it satisfies the request. Honor explicit constraints such as an exact version or “latest”. If meeting the request requires a higher Go minimum, ask for approval before raising it.

Inspect module and checksum diffs for unintended changes. Briefly justify new direct dependencies. Permission to upgrade applies within the requested work.

## Verify changes

Follow project checks. Format changed Go files with `gofmt`. From each affected module run `gofmt -l .`, `go vet ./...` and `go test -race ./...`. Investigate new findings without reformatting unrelated files. Also run configured or available `golangci-lint run` or `staticcheck ./...`, preferring project configuration. Avoid installing linters solely for an unrelated change.

If platform, CGO or compiler limitations prevent race detection, run `go test ./...` and disclose the gap. An actual race report is a defect. Report failures and skipped checks. Verify the minimum toolchain and relevant build variants when available for compatibility-sensitive changes.
