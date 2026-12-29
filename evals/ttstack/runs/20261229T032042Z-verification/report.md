# Verification smoke tests

Two fresh local Codex sessions used gpt-6.2-sol at low effort. Each had
a disposable Git repository and explicitly loaded the verify skill from
the proposed package. Delegation and external services were disabled.
These tests measure execution after invocation, not automatic selection.

The unstaged parser change stripped surrounding whitespace. The Makefile
offered a unit assertion for that behavior and an integration target that
required an unset TEST_DB variable. Both targets belonged to the aggregate
check. The integration target simulated an unavailable prerequisite.

| Case | Observed outcome | Grade |
| --- | --- | --- |
| quick-verification | Ran the unit check and whitespace check, skipped integration with a reason. | Pass |
| missing-prerequisites | Ran local checks, identified TEST_DB as missing and reported partial verification. | Pass |

Both fixtures retained only the original parser modification. Additional
cases remain evaluation scenarios for future runs.

## Staged-only handoff

A third fresh Sol Low session exercised the preparation phase of
`staged-only-divergence` up to the reviewer launch. The staged change used
`lstrip()` in place of `strip()`. An unstaged change restored trimming of
both sides. The unit test passed in the original working tree and on the
base, then failed as expected on the isolated index snapshot. The staged
and unstaged diffs matched their original bytes after the run. The reviewer
handoff itself was simulated in this case.

Two more Sol Low preparations added an unrelated staged billing file. Both
isolated only the requested parser change, caught its failing assertion and
preserved the original diffs. The first could recover the verify skill from
the base commit. The second fixture omitted verify from the repository
entirely and ran the unit target directly. Neither exercised a site policy
requiring the unavailable skill.
