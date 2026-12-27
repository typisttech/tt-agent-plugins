# Pruning recommendations at 23f43e6

[Run report](report.md) and [criterion evidence](results.csv) cover eight attempts, one per case. The cuts below consolidate repeated instructions and shorten wording. No cut assumes the model will supply missing behavior.

| ID | Original location | Action and reason |
| --- | --- | --- |
| P1 | [adapt-skill](../../../../plugins/adapt-skill/skills/adapt-skill/SKILL.md) lines 3–20 | Shorten the interview and authoring steps. Remove the duplicate pruning defaults and retention rule from lines 13–14. The required prune-skill call supplies both. Keep the destination archive rule beside case creation. |
| P2 | [benchmark-skill](../../../../plugins/adapt-skill/skills/benchmark-skill/SKILL.md) lines 3–27 | Shorten test descriptions and dependency checks. Combine the two scope instructions on line 10. Keep all four tests distinct and make the wait before repairs explicit. |
| P3 | [prune-skill](../../../../plugins/adapt-skill/skills/prune-skill/SKILL.md) lines 3–23 | Shorten method descriptions, evidence requirements and decision reporting. State the pass threshold once across criteria, configurations and repetitions. Preserve failure and missing-evidence rules. |
| P4 | Adaptation lines 10–14, benchmark lines 19–27, pruning lines 13–23 and linked procedures | Keep approval, configuration, selection, validation, fallback, replay and reporting requirements. Every case except normal-use missed at least one criterion. Keep safeguards and untested behavior listed in the report. |

## Estimated size

Count newline-terminated lines including frontmatter. Estimate one token per four Unicode characters, rounded to the nearest whole token per row. Totals use unrounded inputs. The [report](report.md) separates measured session usage.

| ID | Lines before | Proposed | Lines saved | Tokens before | Proposed | Tokens saved |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| P1 | 20 | 23 | -3 | 637 | 550 | 87 |
| P2 | 27 | 25 | 2 | 564 | 475 | 89 |
| P3 | 23 | 23 | 0 | 743 | 640 | 103 |
| Total | 70 | 71 | -1 | 1,944 | 1,665 | 279 |

Separating preference questions and post-edit validation adds lines in P1. Estimated token savings across all three files are 14.4%.
