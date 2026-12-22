# Sources and changes

Adapted from Steve Francia’s [Idiomatic Go 1.1.0](https://github.com/spf13/go-skills/tree/050ab39662451d0bba93f9ee01cee163b610e45d/go) at revision `050ab39662451d0bba93f9ee01cee163b610e45d`. Copyright 2026 Steve Francia. Distributed here under the [Apache License 2.0](LICENSE). Typist Tech Limited rewrote and reorganized the material for this plugin. Maintain it independently and review future upstream changes against the local conventions.

| Upstream material under `go/` | Adaptation |
| --- | --- |
| [SKILL.md](https://github.com/spf13/go-skills/blob/050ab39662451d0bba93f9ee01cee163b610e45d/go/SKILL.md) | Seven task-specific entry points. Shared project, design and error guides replace the long general workflow. |
| [References](https://github.com/spf13/go-skills/tree/050ab39662451d0bba93f9ee01cee163b610e45d/go/references) on language, generics, versions and library APIs | Consolidated release index, semantic caveats, API design and focused modernization guidance. |
| Concurrency, HTTP and logging references | Added cancellation and shutdown failure modes, resource-aware concurrency choices and redaction. |
| Testing and diagnostic material | Separated regression testing, troubleshooting and performance measurement. Added CLI tests, fuzzing and profile interpretation. |

The original layout limits give way to private packages at the narrowest appropriate scope. Dependency choices and approval follow [project rules](references/project.md). The adaptation drops sibling-skill requirements, arbitrary abstraction thresholds, tool dependency management, experimental feature catalogs and runtime trivia. It favors current idioms within each supported release. See the [primary Go documentation](references/versions.md) for maintenance checks.
