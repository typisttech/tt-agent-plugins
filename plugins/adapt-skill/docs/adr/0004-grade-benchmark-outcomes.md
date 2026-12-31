# Measure installation impact through task outcomes

Compare pinned installations using identical prompts, fixtures, model configurations and graders. Discovery is part of the effect we want to measure. Reconstructing Codex's inventory or requiring activation would exclude cases where a correctly installed skill went unnoticed.

## Decision

The runner builds each installation once per run from reviewed sources. An empty source list gives the baseline. Disable bundled skills in every generated private configuration. Use a fresh isolated home and workspace for each attempt, sharing only immutable installation files and configuration. Remove post-run installation hashing only after confirming that Codex works with these mounts and no writable path reaches the same files.

Use supported `codex exec` completion signals and output. Grade the final response and resulting workspace together in the job that produced them. Keep evidence for inspection. To grade again, use a fresh attempt. [ADR 0005](0005-reuse-verified-benchmark-results.md) covers reuse of existing verdicts.

## Consequences

- A failed installation blocks the comparison. Successful installation followed by non-discovery or non-use still yields a valid measurement if execution completes. Outcomes alone cannot explain why a variant helped.
- The driver checks comparison completeness and orders jobs. Pruning owns conditional execution. Preparing jobs on demand avoids creating environments for skipped jobs.
- Session rollouts, activation traces, prompt inventory parsing and rescoring saved attempts leave the runner. Record requested settings and any runtime metadata the CLI reports. Missing metadata limits what we can independently confirm.
- The benchmark skill interprets comparisons and history. Preserve older archives. Changes in prompts, baseline contents or grading may prevent direct comparison.

This decision supersedes session verification in [ADR 0001](0001-domain-independent-benchmarks.md), the inventory checks in [ADR 0002](0002-names-only-skill-discovery.md) and mandatory named invocation in [ADR 0003](0003-separate-skill-workflows.md). See the [approved design](../benchmark-design.md) for the migration boundary.
