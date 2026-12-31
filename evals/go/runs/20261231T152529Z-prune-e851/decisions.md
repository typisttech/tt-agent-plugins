# Go pruning decisions

The starting point is [Go 0.4.0 at c3bb7db](https://github.com/typisttech/tt-agent-plugins/tree/c3bb7db17de31be861732dfe9ea1bd2b7d108094/plugins/go). The user delegated all pruning decisions. Keep one Go skill, seven workflows, separate dependency and modernization guides, Go 1.26 compatibility, read-only review and all explicit naming and test rewrite preferences. Keep safety, authorization and untested contracts even after a favorable example. A single pass per model supports cutting narrowly tested reminders, not generalizing across a whole topic.

## Before editing

The [cases](cases.md) define the lettered criteria. [Results](results.csv) include skips. Sol Low missed 43/178, Astra Low missed 6/135 after skipping Sol's failures. Each job had at least one active criterion. Eight invalid CLI attempts were replaced. For the proposed cuts, aim to reduce roughly 6,700 instruction tokens to 4,000. The separate impact test must include every removed behavior. Recheck apparent regressions against both pinned versions.

| ID and location | Proposal and basis |
| --- | --- |
| G01 SKILL.md | Shorten routing and remove repeated checklists. Keep workflow boundaries (log-redaction e), concrete call site (constructor-design b), remedies (diagnosis-only b), workload and metrics (diff-only-performance b,c), and untested workflow obligations. |
| G02 project | Keep floor and verification safeguards (exact-upgrade a,c, parser-tests d, timer-callback c). Shorten tool guidance. |
| G03 dependencies | Keep approval exceptions, priority order and upgrade rules (dependency-approval a–c, major-upgrade a,b). Shorten table and repeated authorization text. |
| G04 modernize | Preserve preview and mechanical scope safeguards (ledger a,d). Require reporting the preview. |
| G05 design | Keep all explicit naming preferences (local-names a–c) and construction contracts. Remove the redundant reminder about distinguishing explicit zero with a pointer (fallback b). Keep visibility rules for other domains. |
| G06 testing | Keep exact test names, parallelism, comparisons, error identity and approved rewrite rules (names-write a,b, names-audit a–d, wrapped-errors-126 b, parser-tests a,c, rewrite-validation b–d, rewrite-clean a,b). Replace verbose examples. Preserve untested CLI, network, fuzz and fake-time details. |
| G07 concurrency | Keep callback panic, join and drain hazards (worker-review a, bounded-admission d, timer-reset c). Remove repeated explanations of range capture, blocked admission, nested deadlock and detached deadline loss after passes (assigned-loop-review a, bounded-admission a,b, deadline-owner a). Keep cancellation safeguards. |
| G08 stdlib | Remove cmp.Or and sequence reminders (fallback a–c, stream a–c), shorten ordering and zero-value explanations (collections a,c, wire-format a,b). Keep stability, path confinement and decoding hazards (collections b, root-path b,d, wire-format c–e). |
| G09 errors | Remove loop cleanup example and repeated wrapping explanation (cleanup a–d, assigned-loop-review b). Keep cause and cleanup contracts. |
| G10 http | Compress client and server advice after client-life a–e and server-life a–d passed. Retain resource and shutdown safeguards, planned closure (server-life e), and untested routing details. |
| G11 logging | Keep LogValuer (log-redaction b), redaction boundaries, levels and destination coverage. Remove repeated logger injection examples. |
| G12 debugging | Remove routine go env, workspace and binary lookup recipes (debug-build a–c), shorten leak discussion (leak-profile a–c), preserve exact flags for untested diagnostics. |
| G13 performance | Keep clean repeated benchmarks (profile-memory b,d), shorten redundant setup and profile explanations. Keep untested probes and reporting requirements. |

## Applied changes

Estimates use the ceiling of characters divided by four per file, consistent with plugin-eval. The invocation file includes frontmatter. Discovery metadata is counted separately by the analyzer. Positive savings denote fewer tokens. Baseline is c3bb7db.

| ID | File | Lines before | Lines after | Tokens before | Tokens after | Saved |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| G01 | SKILL.md | 52 | 44 | 894 | 736 | 158 |
| G02 | project.md | 11 | 11 | 280 | 216 | 64 |
| G03 | dependencies.md | 14 | 9 | 345 | 213 | 132 |
| G04 | modernize.md | 9 | 7 | 195 | 135 | 60 |
| G05 | design.md | 39 | 31 | 976 | 684 | 292 |
| G06 | testing.md | 52 | 37 | 1068 | 808 | 260 |
| G07 | concurrency.md | 32 | 13 | 705 | 388 | 317 |
| G08 | stdlib.md | 21 | 9 | 433 | 236 | 197 |
| G09 | errors.md | 11 | 7 | 349 | 204 | 145 |
| G10 | http.md | 12 | 9 | 381 | 219 | 162 |
| G11 | logging.md | 9 | 7 | 243 | 165 | 78 |
| G12 | debugging.md | 16 | 11 | 439 | 263 | 176 |
| G13 | performance.md | 22 | 12 | 419 | 252 | 167 |
| | Total | 300 | 207 | 6727 | 4519 | 2208 |

The first cut saved 2,325 estimated instruction tokens. After [impact testing](../20261231T153353Z-impact-1c5d/report.md) we spent 117 of those tokens on clearer routing, concrete names in Write, test-rewrite evidence, diagnostic remedies, representative workloads, sorting and planned shutdown. The table reflects that revised candidate. The [focused run](../20261231T154813Z-focus-da8a/report.md) rechecked the eight affected tasks without changing their prompts or grading criteria. No static token figure measures a complete session.

## User decision after the study

For future Go pruning, count distinct baseline cases per criterion on each model, with the skill disabled and a fresh session per case. Vary the scenario or fixture while testing the same behavior. Repeating a case checks consistency and adds no new case.

| Guidance | Minimum distinct passes per model |
| --- | ---: |
| Common Go idioms | 3 |
| Subtle language or library behavior | 5 |
| High-risk correctness requirements | 10 plus explicit user approval for each proposed cut |

Keep guidance after any verified failure pending investigation. Skips and invalid attempts do not count. Preserve explicit conventions and mandatory safeguards regardless of scores. For high-risk cuts, present the specific text, risk and evidence to the user. General delegation does not authorize removal or weakening.

The original study used one baseline case per criterion. Its results do not establish these thresholds. This decision applies prospectively.
