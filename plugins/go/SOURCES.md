# Sources and changes

Adapted from Steve Francia’s [Idiomatic Go 1.1.0](https://github.com/spf13/go-skills/tree/050ab39662451d0bba93f9ee01cee163b610e45d/go) at revision `050ab39662451d0bba93f9ee01cee163b610e45d`. Copyright 2026 Steve Francia. Distributed here under the [Apache License 2.0](LICENSE). Typist Tech Limited rewrote and reorganized the material for this plugin. Maintain it independently and review future upstream changes against the local conventions.

| Upstream material under `go/` | Adaptation |
| --- | --- |
| [SKILL.md](https://github.com/spf13/go-skills/blob/050ab39662451d0bba93f9ee01cee163b610e45d/go/SKILL.md) | Version 0.3.0 combines the seven workflows from [0.2.0](https://github.com/typisttech/tt-agent-plugins/tree/bdb1a8809210e57870487db77189634e3f19a02a/plugins/go) in [one skill](skills/go/SKILL.md). Shared rules cover scope, reproduction and verification. The ten topic guides are unchanged. |
| [References](https://github.com/spf13/go-skills/tree/050ab39662451d0bba93f9ee01cee163b610e45d/go/references) on language, generics, versions and library APIs | Replaced the release index with scoped `go fix` previews and contract checks. See the [Go 1.26 decision](docs/adr/0001-go-fix.md). |
| Concurrency, HTTP and logging references | Added cancellation and shutdown failure modes, resource-aware concurrency choices and redaction. |
| Testing and diagnostic material | Separated regression testing, troubleshooting and performance measurement. Added CLI tests, fuzzing and profile interpretation. |

The original layout limits give way to private packages at the narrowest appropriate scope. Dependency choices and approval follow [the dependency guide](skills/go/references/dependencies.md). The adaptation drops sibling-skill requirements, arbitrary abstraction thresholds, tool dependency management, experimental feature catalogs and runtime trivia. It favors current idioms within each supported release.

## Typist Tech test names

Typist Tech supplied the [test naming instructions](https://github.com/typisttech/tt-agent-plugins/blob/d1404bd41af7c3a020415231152724b4fb675d04/plugins/go-checks/skills/go-test-names/SKILL.md) as project conventions. The [repository license](../../LICENSE) covers these instructions. The [testing guide](skills/go/references/testing.md#top-level-test-names) keeps the rules in one place for implementation, testing and review. See the [naming decisions](../../evals/go/runs/20261227T182040Z-names-5946/decisions.md).

## Error assertions

After the [WPry review](https://github.com/typisttech/wpry/pull/259#discussion_r5028266681), we updated the [testing guide](skills/go/references/testing.md#assertions-and-fixtures) to distinguish error identity from diagnostic wording. We consulted the [Go Wiki](https://go.dev/wiki/TestComments#test-error-semantics), [Google's Go Style Guide](https://github.com/google/styleguide/blob/7019387885485a3927dfffd16fc0298c1a18a257/go/decisions.md#test-error-semantics) under [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/) and the [Go 1.26 errors package](https://pkg.go.dev/errors@go1.26.0#AsType) under the [Go license](https://go.dev/LICENSE).

## Go 0.4.0

Adapted Google's [Variable names](https://github.com/google/styleguide/blob/34f11c0910c344ce1bb620473c4fae281da95bd8/go/decisions.md#variable-names) under [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/). The [design guide](skills/go/references/design.md#variable-names) condenses the examples, omits line counts and adds Typist Tech's preferred names and review conventions.

[Issue #45](https://github.com/typisttech/tt-agent-plugins/issues/45) prompted the [test rewrite checks](skills/go/references/testing.md#test-rewrites) for both authors and reviewers. The [modernization](skills/go/references/modernize.md) and [dependency](skills/go/references/dependencies.md) guides preserve the policies from [0.3.0](https://github.com/typisttech/tt-agent-plugins/blob/d723e7f5ee60fb90f9283a2c6bd00f6714083dea/plugins/go/skills/go/references/project.md).
