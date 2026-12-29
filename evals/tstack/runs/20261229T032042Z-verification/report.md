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

Both fixtures retained only the original parser modification. The other
cases remain evaluation scenarios for future runs.
