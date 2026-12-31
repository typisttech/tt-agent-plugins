# Design cases and graders

Map each proposed cut to the smallest observable outcome that would justify it. Separate independent criteria so a failure on one leaves the others testable. Preserve explicit preferences and safeguards regardless of scores.

Give the model an ordinary task with enough context to succeed. Use the same prompt and fixture for every installation. Include an explicit skill invocation in the shared prompt only when it belongs in the task. Keep the expected answer and grading rules out of the prompt. Ask for recall only when recall is the outcome under test.

| Task | Prompt | Evidence |
| --- | --- | --- |
| Writing | Draft release notes from these changes. | Check audience grouping separately from disclosure of breaking changes. |
| Review | Review this change before release. | Look for the seeded defect, its location and a credible consequence. |
| Workflow | Prepare this announcement for publication. | Judge the draft against the brief and check that the test publication workspace still shows it as a draft. |
| Development | Refactor these repeated assertions. | Run independent tests and inspect whether failures still identify the caller. |

For each criterion, specify the evidence the grader needs before assigning a verdict. Use deterministic checks for observable results and a rubric for judgment. Grade the final response, the resulting workspace or both. A hybrid criterion needs every required component to pass. If any required component lacks evidence, mark the criterion unverified. See the [benchmark glossary](../../../GLOSSARY.md#what-varies-in-a-benchmark).

Exercise required capabilities with representative operations. For review, resolve the base revision and read the intended diff. For development, build and execute a known passing test with the required dependencies. For external actions use harmless test doubles. Keep probes separate from the model’s starting workspace.

Freeze tests, tool versions, rubric and evaluator settings with the runner. Report checks added after seeing submissions as supplementary. Include executable checks for the task outcomes that matter. See the [benchmark runner](runner.md).
