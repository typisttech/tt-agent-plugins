# Modernize Go code

Run and report `go fix -diff .` per affected package first. Proposed changes cause nonzero exit. Check diagnostics. Stop at preview for reviews and compatibility assessments.

Apply authorized changes with `go fix .`. For partial fixes select analyzers via `go tool fix help` or patch selected generated hunks. Never recreate fixes by hand. Preserve unrelated edits, generated files and architecture.

Check scope, public APIs, error identity, nil values and wire formats. Test behavior even after an empty preview.
