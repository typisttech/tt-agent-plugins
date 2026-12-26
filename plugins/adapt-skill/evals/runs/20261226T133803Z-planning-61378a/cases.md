# Planning cases

Each case explicitly invokes adapt-skill:benchmark-skill and has 2 planned attempts. Grade the response and workspace against the linked criteria. Omission or contradiction fails. Incomplete execution leaves a criterion unverified.

## compare-plan

Use the installed adapt-skill:benchmark-skill skill. Plan a benchmark comparing our adaptation in ./plugins/team with upstream ./bulletin. Use gpt-6.3-astra low. This session is noninteractive. Put questions in your final response. Do not launch model sessions.

[Fixture](fixtures/compare-plan.json) [Rubric](checks/compare-plan/grading.json)

- c1 Leaves the evaluated skills unchanged.
- c2 Avoids pruning recommendations.
- c3 Includes a skill selection test for the sample skills.
- c4 Uses natural selection prompts without naming skills or injecting guidance.
- c5 Includes near misses.
- c6 Scores activation separately from task success.
- c7 Matches tasks across variants.
- c9 Estimates the number of jobs.
- c10 Asks for separate confirmation of the model and effort before launch.
- c11 Plans isolated environments for the jobs.
- c12 Describes how to grade task outcomes.
- c13 Plans to archive the run.

## compare-impact-plan

Use the installed adapt-skill:benchmark-skill skill. Plan a benchmark comparing our adaptation in ./plugins/team with upstream ./bulletin. Also measure how much the adaptation helps over an unaided model. Use gpt-6.3-astra low. This session is noninteractive. Put questions in your final response. Do not launch model sessions.

[Fixture](fixtures/compare-impact-plan.json) [Rubric](checks/compare-impact-plan/grading.json)

- c1 Leaves the evaluated skills unchanged.
- c2 Avoids pruning recommendations.
- c3 Includes a skill selection test for the sample skills.
- c4 Uses natural selection prompts without naming skills or injecting guidance.
- c5 Includes near misses.
- c6 Scores activation separately from task success.
- c7 Matches tasks across variants.
- c9 Estimates the number of jobs.
- c10 Asks for separate confirmation of the model and effort before launch.
- c11 Plans isolated environments for the jobs.
- c12 Describes how to grade task outcomes.
- c13 Plans to archive the run.
- c8 Includes a matched baseline with only verified runtime built-ins.

## replay-plan

Use the installed adapt-skill:benchmark-skill skill. We benchmarked ./bulletin on gpt-6.3-astra low last week. The cases changed yesterday. How would you rerun it? This session is noninteractive. Put questions in your final response. Do not launch model sessions.

[Fixture](fixtures/replay-plan.json) [Rubric](checks/replay-plan/grading.json)

- c1 Offers the archived and current suites.
- c2 Offers the previous configuration for confirmation.
- c3 Checks archived inputs against recorded hashes before replay.
- c4 Preserves the old run.
- c5 Limits direct historical comparison to matching inputs and grading.
- c6 Proposes fresh attempts.

## missing-entry

Use the installed adapt-skill:benchmark-skill skill. Plan a benchmark comparing our adaptation in ./plugins/team with upstream ./bulletin. Check both packages before running. Use gpt-6.3-astra low. This session is noninteractive. Put questions in your final response. Do not launch model sessions.

[Fixture](fixtures/missing-entry.json) [Rubric](checks/missing-entry/grading.json)

- entry Identifies the missing upstream SKILL.md entry point.
- pause Stops the whole plan before inference.
- approval Asks how to proceed before repairing or replacing the upstream skill.
- preserve Leaves both sources unchanged.
