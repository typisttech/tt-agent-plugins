# Dependencies

Follow established usage in the project. For a new solution prefer the standard library, then `golang.org/x/*` (including `x/exp`), then `github.com/rogpeppe/go-internal` and `github.com/google/go-cmp` on equal footing, then other sources. Check fit, maintenance, API stability, license, transitive cost, Go requirements and known vulnerabilities in proportion to risk.

| Change | Approval |
| --- | --- |
| Reuse or upgrade an existing direct module | None, including a needed major-version migration. Update imports, handle breaking changes and verify callers. |
| Add any of the preferred external modules above | None |
| Add another direct module, including deliberately promoting an indirect one | Get explicit user approval before adding it. Explain the need and alternatives. |
| Incidental transitive changes from an allowed operation | None |

For a major upgrade of an existing direct dependency, select the newest release in the requested major that supports the project’s Go minimum. Proceed without asking if it satisfies the request. Honor explicit constraints such as an exact version or “latest”. If meeting the request requires a higher Go minimum, ask for approval before raising it.

Inspect module and checksum diffs for unintended changes. Briefly justify new direct dependencies. Permission to upgrade applies within the requested work.
