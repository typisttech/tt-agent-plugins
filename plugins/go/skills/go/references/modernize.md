# Modernize Go code

Before modernizing Go code, run `go fix -diff .` in each affected package. A proposed diff gives a nonzero exit status. Check diagnostics for actual errors. For reviews and compatibility assessments, stop at the preview.

For routine edits, modernize only touched code. Review the preview for scope and behavior. Preserve unrelated edits, generated files and the existing architecture.

Let `go fix .` write the changes. For a partial fix, narrow the analyzers with flags from `go tool fix help` or apply selected hunks of the generated diff with a patch tool. Do not reimplement suggested fixes by hand.

Check the resulting diff for changes to public APIs, error identity, nil values and wire formats. Test behavior even when the tool suggests no changes.
