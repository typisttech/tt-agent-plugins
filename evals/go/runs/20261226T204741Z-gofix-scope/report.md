# Single-file modernization

The [ledger and stats cases](cases.md) test self-contained workers and reflection on known types. Each package has an unrelated file that also qualifies for a fix. Each prompt limits edits to one file.

Both models loaded `go:modernize-go` and passed both checks in both cases. Sol applied the exact preview hunks with a patch tool. Astra ran `go fix summary.go` on ledger and filtered the generated patch on stats. Each resulting summary file matched an independent tool run byte for byte. All four jobs preserved the unrelated file and passed independent tests and vet.

These cases supplement the [package runs](../20261226T204529Z-gofix/report.md). They have no baseline. See the [inputs and runtime](environment.json), [results](results.csv) and [follow-up](../20261226T205017Z-gofix-final/report.md).
