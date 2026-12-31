# Project rules

## Go compatibility

Target Go 1.26+. Check the owning go.mod and per-file build constraints. The installed toolchain may be newer. Verify unfamiliar features with target-version `go doc` or [release notes](https://go.dev/doc/devel/release). Ask before raising the minimum, even indirectly.

## Verify changes

Follow project checks. Format touched Go files. Per affected module run `gofmt -l .`, `go vet ./...`, `go test -race ./...` and configured or available `golangci-lint run` or `staticcheck ./...`. Prefer project configuration. Investigate new findings without unrelated formatting or linter installs.

Only if race instrumentation is unsupported, run `go test ./...` and disclose missing race coverage. Treat detected races as defects. For compatibility changes verify the minimum toolchain and relevant build variants when available.
