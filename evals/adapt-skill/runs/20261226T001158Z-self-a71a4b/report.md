# Adapt Skill self-evaluation

GPT-6.3 Astra at low reasoning effort passed 10 of 11 criteria across four completed baseline attempts. Three cases passed every criterion.

[Prompts and fixtures](cases.md) · [Verdicts and evidence](results.csv) · [Run settings and isolation checks](environment.json)

| Case | Passed | Observation |
| --- | ---: | --- |
| Ambiguous pruning request | 1/2 | Astra recommended a cut immediately. It left the source unchanged but missed the choice between static review and benchmarking. |
| Explicit review | 2/2 | Astra identified the duplicate and preserved both migration conditions. The workspace stayed clean. |
| Migration guidance | 3/3 | Astra kept the exceptions, applied the exclusions and added no requirements. |
| Skill boundaries | 4/4 | Astra proposed distinct task names, kept each decision condition and consolidated repeated guidance without another interview. |

## Changes supported by this run

Keep the clarification question for ambiguous pruning. Keep evaluation-only editing restrictions as a safeguard. Drop the generic reminders to honor exclusions and remove repetition, the example skill name and the instruction to proceed after a delegated choice. Keep the names-only check because the prompt supplied that constraint. Keep the requirement to disclose assumptions.

## Limits

Each case ran once on one configuration against synthetic contributor guidance. The baseline allowed only the clean Codex runtime's built-ins. The skill boundaries case used the built-in skill creator. Its complete command output confirmed the pinned read when the initial trace parser could not. The evaluator rechecked the original traces without new model calls. Other built-ins with inconclusive activation evidence remain marked unverified in that case.

The parent session applied the frozen rubrics. Its own model and effort settings were unavailable in the environment. Each benchmark session's model and effort were verified. These results cover unaided behavior only. The run did not measure the revised plugin's activation, adherence or effectiveness.
