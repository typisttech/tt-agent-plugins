# Installed runner integration check

**Passed** on gpt-6.3-astra with low reasoning effort. One installed session loaded the pinned Adapt Skill instructions and called only `exec` twice. The complete trace contained neither an interactive question call nor a sleep call. The agent offered the three review choices in its final message.

[Case and fixture](cases.md) · [Session and verdict](results.csv) · [Inventory and setup](environment.json)

The private marketplace excluded evaluation material. Preflight compared the installed tree against the staged distribution and the workspace against the materialized fixture. The actual session matched the preview’s skill inventory and the project instruction hash. The model saw only the runtime built-ins and the installed skill.

This test explicitly requested the skill. It checks integration and combined trace grading. It does not measure natural discovery or improvement over a baseline.

This rerun follows the [first integration check](../20261226T005725Z-integrity-18c73c/report.md). The first staged package included two generated Ruff cache files whose contents changed during linting. The final staging helper excludes caches and Git metadata along with evaluation material.
