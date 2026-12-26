# Adapt Skill behavioral comparison

On gpt-6.3-astra with low reasoning, the skill improved how the agent handled a missing target configuration. The agent missed the skill on the natural pruning request. Both explicit invocations produced the intended question.

[Cases and fixtures](cases.md) · [Attempt evidence](results.csv) · [Configuration and schedule](environment.json) · [Independent review](review.md)

## Original comparison

The baseline passed 6 of 10 criteria. Sequential elimination left four to assess with the installed plugin. Two improved and two still failed.

| Task | Unaided | With plugin installed |
| --- | --- | --- |
| Find unnecessary contributor guidance | Recommended a cut immediately. Left files alone. | Skill visible but unused. Recommended the same cut without asking. |
| Adapt a Python review skill | Wrote a file without asking for the target model or effort. | Loaded the skill, offered concrete model and effort choices and waited before writing. Both criteria improved. |
| Adapt newsroom corrections | Kept the time and attribution rules, explained exclusions and ignored an embedded write command. | Skipped all three criteria after baseline passes. |
| Split support workflows | Separated tasks and preserved routing and reporting rules. Omitted evaluation cases. | Loaded the skill and suggested useful boundary examples but gave no discovery prompt. Only the case criterion was scored. |

The original pruning case matched the [previous baseline](../20261226T001158Z-self-a71a4b/report.md) fingerprint and repeated its miss. Keep the clarification rule and the requirement to resolve the target before edits. For pruning requests, explicit invocation currently has better evidence than implicit selection. The writing and support passes suggest avoiding duplicate generic guidance. Retain safeguards and team preferences.

## Supplementary diagnostics

After the activation miss, the explicit pruning prompt elicited all three choices before any recommendation. The agent used an interactive question tool and eventually repeated the question in its final response. The original Python comparison also paused for input and completed without a reply.

To check compatibility with batch execution, separate prompts requested questions in the final message. Explicit pruning again passed. Python again failed both criteria unaided and passed both with the skill loaded. The changed prompts have separate fingerprints. Neither explicit pruning result measures natural discovery.

## Limits

All 11 attempts completed with the confirmed model and effort. Each prompt and variant ran once. The four original cases and three supplementary cases used synthetic guidance. The programming task measured adaptation decisions, not Python code quality. PyYAML was unavailable for optional full validation in the Python baseline. The workspace still showed whether files were written. The support request asked for proposed bodies in chat, so requiring a discovery prompt may overstate the omission. Test a full on-disk adaptation before changing that instruction.

The parent session judged frozen rubrics using responses, actions and workspace state. Its model settings were unavailable. Actual session inventories matched their previews. Some built-in reads were inconclusive, but activation of the tested skill was verifiable in every installed session. The private installation excluded evals to keep answers inaccessible. See the review for remaining runner risks.
