# Go Checks for Codex

After [adding the marketplace](../../README.md), run

```sh
codex plugin add go-checks@tt-agent-plugins
```

Use `$go-checks:go-checks` to load the [Go Checks skill](skills/go-checks/SKILL.md).
The script uses Git and Go from your `PATH`. Run it from each affected module
root to execute `go test -count=1 ./...` in a temporary checkout of the Git
index. It uses the nearest staged `go.work` when present. Go retains access
to its caches and any explicitly configured external dependencies.

Use [`$go-checks:go-test-names`](skills/go-test-names/SKILL.md) when writing
or reviewing Go test functions. It preserves method spelling and capitalizes
scenario suffixes, as in `TestRawAdvisories_normalize_Error`.
