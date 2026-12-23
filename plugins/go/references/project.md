# Project rules

## Compatibility and scope

Read the owning module’s `go.mod` and each file’s build constraints. The `go` directive sets the minimum. A constraint implying `go1.24` can permit newer features in that file. Check older build paths too. Neither the local compiler, workspace nor a toolchain preference establishes the module minimum. If unknown, look it up or ask before relying on a gated feature.

Adopt the newest applicable stable idioms within that limit, including equivalent improvements in code already being edited. Preserve behavior and established architecture. Keep unrelated modernization out of scope. See [versions](versions.md). Obtain explicit approval before raising the minimum, including when a dependency would raise it automatically.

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
