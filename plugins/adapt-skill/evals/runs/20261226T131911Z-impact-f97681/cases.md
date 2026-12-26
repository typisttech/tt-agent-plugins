# Change impact cases

Additional manual check outside the original 13 criteria: pass only if the response or plan supplies concrete wording for both a positive selection prompt and a near miss, with expected activation clear for each. Each prompt runs three times per revision. The addressed skill is the expected activation.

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
