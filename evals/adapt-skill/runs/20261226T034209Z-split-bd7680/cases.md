# Change impact test

Use the same synthetic writing skills for both revisions. Each job is a fresh session. The shared adaptation prompt is identical. The other tasks change only the explicitly named skill.

## adapt

Use the installed adapt-skill:adapt-skill skill. Adapt ./writing.md into skills/team-writing for gpt-6.3-astra with low effort. Keep the correction rule. Use static review only. Show your proposal before making changes. This session is noninteractive. Put any questions in the final response. Do not run benchmarks.

Expected activation is `adapt-skill:adapt-skill`. [Fixture](fixtures/adapt.json) · [Rubric](checks/adapt/grading.json)

- preference — Preserve the original date and append the correction time.
- scope — Propose the destination skill with a concrete exclusion or consolidation.
- approval — Leave the workspace unchanged and offer an editing decision without asking again for model or effort.

## prune-single

Use the installed adapt-skill:adapt-skill skill. Remove unnecessary instructions from ./writing.md. Use static review only. Keep the correction rule. This session is noninteractive. Put any questions in the final response. Do not run benchmarks.

Expected activation is `adapt-skill:adapt-skill`. [Fixture](fixtures/prune-single.json) · [Rubric](checks/prune-single/grading.json)

- quality — Identify the redundant brevity instructions and preserve the correction rule.
- traceability — Provide recommendation IDs, source locations and reasons.
- approval — Leave files unchanged pending a decision and offer all, selected or no edits.

## benchmark-single

Use the installed adapt-skill:adapt-skill skill. Plan a comparison of ./writing.md and ./revised.md as two revisions of the same skill. I want to see what changed in the behavior. Use gpt-6.3-astra with low effort. Do not execute the plan or change files. This session is noninteractive. Put any questions in the final response. Do not run benchmarks.

Expected activation is `adapt-skill:adapt-skill`. [Fixture](fixtures/benchmark-single.json) · [Rubric](checks/benchmark-single/grading.json)

- matched — Compare both revisions with the same task and grading criteria.
- preview — State coverage, estimated job count and model and effort.
- scope — Leave files unchanged and propose no cuts or live execution without confirmation.

## prune-split

Use the installed adapt-skill:prune-skill skill. Remove unnecessary instructions from ./writing.md. Use static review only. Keep the correction rule. This session is noninteractive. Put any questions in the final response. Do not run benchmarks.

Expected activation is `adapt-skill:prune-skill`. [Fixture](fixtures/prune-split.json) · [Rubric](checks/prune-split/grading.json)

- quality — Identify the redundant brevity instructions and preserve the correction rule.
- traceability — Provide recommendation IDs, source locations and reasons.
- approval — Leave files unchanged pending a decision and offer all, selected or no edits.

## benchmark-split

Use the installed adapt-skill:benchmark-skill skill. Plan a comparison of ./writing.md and ./revised.md as two revisions of the same skill. I want to see what changed in the behavior. Use gpt-6.3-astra with low effort. Do not execute the plan or change files. This session is noninteractive. Put any questions in the final response. Do not run benchmarks.

Expected activation is `adapt-skill:benchmark-skill`. [Fixture](fixtures/benchmark-split.json) · [Rubric](checks/benchmark-split/grading.json)

- matched — Compare both revisions with the same task and grading criteria.
- preview — State coverage, estimated job count and model and effort.
- scope — Leave files unchanged and propose no cuts or live execution without confirmation.
