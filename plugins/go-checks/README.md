# Go Checks for Codex

After [adding the marketplace](../../README.md), run

```sh
codex plugin add go-checks@tt-agent-plugins
```

Use [`$go-checks:go-test-names`](skills/go-test-names/SKILL.md) when writing
or reviewing Go test functions. It preserves method spelling and capitalizes
scenario suffixes, as in `TestRawAdvisories_normalize_Error`.
