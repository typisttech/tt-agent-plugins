# Project rules

## Go compatibility

These rules apply to projects targeting Go 1.26 or later. Check the owning module's `go.mod` and each file's build constraints. The installed toolchain can be newer than the module minimum. Verify unfamiliar features with `go doc` on the target release or the [Go release notes](https://go.dev/doc/devel/release). Get explicit approval before raising the minimum, including through dependencies.

## Verify changes

Follow project checks. Format changed Go files with `gofmt`. From each affected module run `gofmt -l .`, `go vet ./...` and `go test -race ./...`. Investigate new findings without reformatting unrelated files. Also run configured or available `golangci-lint run` or `staticcheck ./...`, preferring project configuration. Avoid installing linters solely for an unrelated change.

If platform, CGO or compiler limitations prevent race detection, run `go test ./...` and disclose the gap. An actual race report is a defect. Report failures and skipped checks. Verify the minimum toolchain and relevant build variants when available for compatibility-sensitive changes.
