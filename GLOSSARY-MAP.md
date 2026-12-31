# Plugin terminology and decisions

## Contexts

| Glossary | Scope | Decisions |
| --- | --- | --- |
| [Adapt Skill](plugins/adapt-skill/GLOSSARY.md) | How to adapt a skill and measure its effect on agent behavior. | [Benchmark scope](plugins/adapt-skill/docs/adr/0001-domain-independent-benchmarks.md), [skill inventory](plugins/adapt-skill/docs/adr/0002-names-only-skill-discovery.md), [workflow boundaries](plugins/adapt-skill/docs/adr/0003-separate-skill-workflows.md), [outcome grading](plugins/adapt-skill/docs/adr/0004-grade-benchmark-outcomes.md), [original archives](plugins/adapt-skill/docs/adr/0005-reuse-one-original.md), [grader context](plugins/adapt-skill/docs/adr/0006-limit-grader-context.md), [job budgets](plugins/adapt-skill/docs/adr/0007-budget-before-freeze.md), [regression gates](plugins/adapt-skill/docs/adr/0008-gate-behaviors-before-refinement.md), [interrupted evidence](plugins/adapt-skill/docs/adr/0009-interrupted-evidence.md), [study retention](plugins/adapt-skill/docs/adr/0010-keep-studies-separate.md) |
| [Go engineering](plugins/go/GLOSSARY.md) | How Go workflows combine and which changes count as mechanical modernization. | [When to use go fix](plugins/go/docs/adr/0001-go-fix.md), [one Go skill](plugins/go/docs/adr/0002-one-go-skill.md) |
| [ttstack](plugins/ttstack/GLOSSARY.md) | How dependent changes are coordinated, what a review covers and who owns findings. | [Verification and review](plugins/ttstack/docs/adr/0001-separate-verification-and-review.md), [finding history](plugins/ttstack/docs/adr/0002-parent-owns-review-history.md), [review snapshots](plugins/ttstack/docs/adr/0003-review-the-requested-snapshot.md), [local coordination](plugins/ttstack/docs/adr/0004-local-coordination.md) |

## Relationships

A Go modernization can pass the project's checks and still change a public
contract. The Go plugin defines what counts as a mechanical change. ttstack
defines how to verify the change and track any review findings.

Adapt Skill can benchmark how an agent uses either plugin. The benchmark
assesses the skill's effect across cases. A ttstack review assesses a
particular change. The [repository packaging decision](docs/adr/0001-keep-evaluations-outside-plugin-packages.md)
explains why evaluation cases live outside installed plugins.
