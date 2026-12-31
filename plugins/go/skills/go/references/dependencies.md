# Dependencies

Follow project usage. Prefer the standard library, then `golang.org/x/*` (including x/exp), then `github.com/rogpeppe/go-internal` or `github.com/google/go-cmp` equally.

Within scope, proceed without approval for preferred modules, existing direct upgrades (including major versions) and incidental transitive changes. For any other direct addition, including promoting an indirect dependency, explain the need and alternatives and get explicit approval first.

Choose the newest compatible release in the requested major. Honor exact or latest constraints. Ask before raising the Go minimum. Update imports, handle breaking changes and verify callers.

Justify new direct dependencies. Check fit, maintenance, stability, license, transitive cost, Go requirements and vulnerabilities proportionally. Inspect module and checksum diffs.
