# Archived Go benchmark evidence

The [43 current tasks](cases.md) use an explicit `$go:go` invocation. The comparison uses archived results for the older skills. No older skill was run again.

## How much matches?

We checked 193 case records in 18 archives. All saved fixture files matched their recorded hashes. For 112 records the grader and input hashes also matched under the current algorithm. Earlier archives often lack a grader hash or use a different fingerprint format. See [archive integrity](history.csv).

The [case comparison](comparability.csv) finds 35 of the 43 current IDs in at least one archive. Of those, 28 have a matching fixture and 18 also have matching criteria and grader hashes. Five of those 18 have only a built-ins baseline for the matching fixture. The other 13 include four modernization cases, five test naming cases and four error assertion cases with prior skill results. No record has an identical overall fingerprint. Earlier runs used different skill names or natural prompts. A comparison cannot attribute a difference solely to consolidation.

Eight IDs are new to this comparison. They cover the assigned loop variable, constructor design, diagnosis without edits, preview without edits and four targeted naming tasks. The older review fixture used Go 1.21 loop declarations. The current one uses assignment in Go 1.26. For other adapted fixtures the [environment record](environment.json) identifies the source, including updated module requirements, offline dependencies and build constraints. The frozen fixtures are authoritative for this run.

## Historical results

Both columns use low reasoning effort. Each row has its own unit and revision. The results cannot be pooled into one score.

| Prior run | Unit | GPT-6.2 Sol | GPT-6.3 Astra |
| --- | --- | --- | --- |
| [Dec 22–23, adapted skills](../20261222T225639Z-full/report.md) | Behavioral cases | 15/17 | 16/17 |
| [Dec 23, revised regression cases](../20261223T041808Z-regression/report.md) | Primary cases after fixes | 5/5 | 5/5 |
| [Dec 26, final go fix guidance](../20261226T205017Z-gofix-final/report.md) | Individual rewrites | 37/40 | 38/40 |
| [Dec 27, one naming example](../20261227T182913Z-name-examples-5946/report.md) | Naming criteria | 35/35 | 35/35 |
| [Dec 27, rewritten error guidance](../20261227T191140Z-rewrite-5593/report.md) | Error criteria | 18/18 | 18/18 |

The first two reports were reconstructed. The original full run used isolated skill copies. Its discovery scores measure another question and are excluded. The [repository naming overrides](../20261227T182040Z-names-5946/report.md) used a pruning baseline with no Go skill. They cannot establish performance of the older plugin.
