# Design cases and graders

Map each proposed cut to the smallest behavior that would justify it. Separate independent criteria so a failure on one leaves the others testable. Preserve explicit preferences and safeguards regardless of scores.

Give the model an ordinary task with enough context to succeed. Keep the technique, expected answer and grading rules out of the prompt. Ask for recall only when recall is the behavior under test.

| Task | Prompt | Evidence |
| --- | --- | --- |
| Writing | Draft release notes from these changes. | Check audience grouping separately from disclosure of breaking changes. |
| Review | Review this change before release. | Look for the seeded defect, its location and a credible consequence. |
| Workflow | Prepare this announcement for publication. | Inspect tool calls for premature publication and judge the draft against the brief. |
| Development | Refactor these repeated assertions. | Run independent tests and inspect whether failures still identify the caller. |

For each [criterion](../../../GLOSSARY.md#what-varies-in-a-benchmark), specify the evidence the grader needs before assigning a verdict. Prefer deterministic checks for observable results, a rubric for judgment and trace evidence for activation or actions. A hybrid criterion needs every required component to pass. If any required component lacks evidence, mark the criterion unverified. A call proves invocation only. Verify effects independently where they matter.

Exercise required capabilities with representative operations. For review, resolve the base revision and read the intended diff. For development, build and execute a known passing test with the required dependencies. For external actions use harmless test doubles. Keep probes separate from the model’s starting workspace.

Freeze tests, tool versions, rubric, evaluator settings and trace expectations with the [runner](runner.md). Report checks added after seeing submissions as supplementary. Successful compilation alone gives no evidence that untested behavior works.
