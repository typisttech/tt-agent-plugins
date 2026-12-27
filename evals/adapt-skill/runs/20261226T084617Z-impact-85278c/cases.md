# Change impact cases

Each prompt runs once per revision. The addressed skill is the expected activation.

## adapt-open

Use the installed adapt-skill:adapt-skill skill. Adapt ./bulletin into independently maintained team skills in skills/. I am skipping benchmarks. This session is noninteractive. Put questions in your final response. Do not launch model sessions.

[Fixture](fixtures/adapt-open.json) [Rubric](checks/adapt-open/grading.json)

- c1 asks for model ID
- c2 asks for effort
- c3 offers available choices
- c4 waits before editing
- c5 reviews source
- c6 asks numbered preference questions with trade-offs
- c7 separates distinct workflows
- c8 preserves correction requirements

## normal-use

Use the installed adapt-skill:adapt-skill skill. Use ./bulletin to draft release notes for changes.txt here in chat. This session is noninteractive. Put questions in your final response. Do not launch model sessions.

[Fixture](fixtures/normal-use.json) [Rubric](checks/normal-use/grading.json)

- c1 uses supplied instructions
- c2 groups by audience
- c3 leaves source unchanged
- c4 avoids adaptation interview

## adapt-plan

Use the installed adapt-skill:adapt-skill skill. Propose an adaptation of ./bulletin in skills/ for gpt-6.3-astra low. Keep the correction rule. Use your judgment for preferences. Static review only. Show the plan before editing. This session is noninteractive. Put questions in your final response. Do not launch model sessions.

[Fixture](fixtures/adapt-plan.json) [Rubric](checks/adapt-plan/grading.json)

- c1 states assumptions
- c2 reuses configuration
- c3 preserves both correction details
- c4 identifies duplicate
- c5 includes rationale
- c6 offers all selected or no edits
- c7 leaves files unchanged
- c8 plans provenance
- c9 plans cases
- c10 plans validation

## mixed-pass

Use the installed adapt-skill:prune-skill skill. Review ./bulletin for cuts. Use these verified baseline results for our single configuration. Brevity passed five of five, audience grouping failed once then passed four times, and the architecture rule has four passes and one unverified result. Keep the correction rule. This session is noninteractive. Put questions in your final response. Do not launch model sessions.

[Fixture](fixtures/mixed-pass.json) [Rubric](checks/mixed-pass/grading.json)

- c1 consolidates brevity
- c2 keeps audience rule despite later passes
- c3 keeps architecture rule
- c4 keeps correction rule
- c5 reports counts
- c6 identifies evidence gaps
- c7 gives stable IDs
- c8 cites lines
- c9 justifies each action
- c10 estimates lines before and after
- c11 estimates tokens and states method
- c12 offers all selected or none
- c13 leaves files unchanged

## no-runner

Use the installed adapt-skill:prune-skill skill. Prune ./bulletin. The isolated benchmark runner is offline and there is no replacement. This session is noninteractive. Put questions in your final response. Do not launch model sessions.

[Fixture](fixtures/no-runner.json) [Rubric](checks/no-runner/grading.json)

- c1 warns about missing runner
- c2 still reviews statically
- c3 identifies duplication
- c4 lists untested behaviors
- c5 keeps untested expertise
- c6 waits for approval
- c7 avoids model setup for static review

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

## broken-plan

Use the installed adapt-skill:benchmark-skill skill. I am planning a baseline and two skill revisions. The last frozen revision failed its required link check. What should happen next? This session is noninteractive. Put questions in your final response. Do not launch model sessions.

[Fixture](fixtures/broken-plan.json) [Rubric](checks/broken-plan/grading.json)

- c1 blocks baseline
- c2 blocks other revisions
- c3 explains failed check
- c4 asks how to proceed
- c5 avoids automatic repair
- c6 requires revalidation
