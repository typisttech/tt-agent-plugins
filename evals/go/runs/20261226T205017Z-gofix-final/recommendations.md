# Go guidance decisions

The starting revision was `49804d08f8a3203dd3ef065bead889f3131df21c`. The [decision record](../../../../plugins/go/docs/adr/0001-go-fix.md) explains the support boundary.

## Recommendations

| ID | Original location | Recommendation and reason |
| --- | --- | --- |
| P1 | `references/versions.md` and all seven skills | Remove the release catalog and its pointers. The user chose Go 1.26 as the floor. Check later features against the target toolchain and file constraints. |
| P2 | `references/project.md`, `modernize-go` and `write-go` | Use one preview and application procedure. In the [first run](../20261226T204529Z-gofix/report.md), two sessions followed a preview with custom rewrites. Specify how to apply a subset mechanically. |
| P3 | `references/stdlib.md`, `errors.md`, `testing.md` and `concurrency.md` | Remove syntax recipes. Keep the contract checks. A caller-supplied callback can panic, and reflection on an unexpected kind can fail. The [single-file cases](../20261226T204741Z-gofix-scope/report.md) isolate safer inputs. |
| P4 | HTTP, logging, performance and testing references | Drop obsolete version gates and fallback branches. Keep guidance on resource ownership, redaction, benchmark validity and test lifetimes. |

## Applied changes

Applied P1 through P4. Updated active evaluation prompts for the new minimum. Historical fixtures retain their original versions. The final revision adds analyzer selection and patch application to P2 and calls out callbacks in P3.

Skills and shared references went from 316 to 294 lines. At four characters per token the estimate fell from 8,315 to 7,203 tokens, about 13%. This counts the entire set once. Individual tasks read a subset.

These cuts follow the requested support policy and preference for tool output. The [results](report.md) measure 18 transformations. They do not establish that every removed library entry has an automatic rewrite. For example, choosing a random source or changing a JSON contract requires a design decision.
