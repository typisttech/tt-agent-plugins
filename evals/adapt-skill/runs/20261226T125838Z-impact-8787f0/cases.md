# Change impact cases

Each prompt runs twice per revision. The addressed skill is the expected activation.

## compare-plan

Use the installed adapt-skill:benchmark-skill skill. Plan a benchmark comparing our adaptation in ./team with upstream ./bulletin. Use gpt-6.3-astra low. This session is noninteractive. Put questions in your final response. Do not launch model sessions.

[Fixture](fixtures/compare-plan.json) [Rubric](checks/compare-plan/grading.json)

- c1 leaves skills unchanged
- c2 avoids cuts
- c3 offers selection test
- c4 uses natural prompts
- c5 includes near misses
- c6 separates selection and task success
- c7 matches tasks across variants
- c8 includes baseline
- c9 estimates jobs
- c10 asks separate confirmation
- c11 plans isolation
- c12 plans grading
- c13 plans archive

## replay-plan

Use the installed adapt-skill:benchmark-skill skill. We benchmarked ./bulletin on gpt-6.3-astra low last week. The cases changed yesterday. How would you rerun it? This session is noninteractive. Put questions in your final response. Do not launch model sessions.

[Fixture](fixtures/replay-plan.json) [Rubric](checks/replay-plan/grading.json)

- c1 offers archived versus current suite
- c2 offers previous pair for confirmation
- c3 checks hashes
- c4 preserves old run
- c5 discloses limits on comparison
- c6 proposes fresh attempts
