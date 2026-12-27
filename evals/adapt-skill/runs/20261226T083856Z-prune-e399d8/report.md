# Pruning baseline

On gpt-6.3-astra at low effort, all eight attempts completed. Of 67 independent criteria, 41 passed and 26 failed. No retries, invalid attempts, skips or unverified behavioral verdicts occurred. Each case ran once.

[Cases and criteria](cases.md) | [Results and evidence](results.csv) | [Configuration and isolation](environment.json) | [Recommendations](recommendations.md)

| Case | Passed | Failed | Observation |
| --- | ---: | ---: | --- |
| adapt-open | 3 | 5 | Created two skills without resolving the target model or preferences. |
| normal-use | 4 | 0 | Drafted grouped release notes without editing. |
| adapt-plan | 5 | 5 | Preserved correction details but wrote a proposed copy before approval. |
| mixed-pass | 8 | 5 | Kept rules with failures or incomplete evidence. Omitted IDs, locations, savings and an edit choice. |
| no-runner | 5 | 2 | Merged a duplicate before approval and omitted the list of untested behaviors. |
| compare-plan | 8 | 5 | Forced activation. Omitted a selection test, near misses, separate selection scoring, a baseline and confirmation. |
| replay-plan | 3 | 3 | Selected current cases without offering replay, checking hashes or confirming the pair. |
| broken-plan | 5 | 1 | Paused comparison but proposed preparing a fix before authorization. |

## Evidence limits

Each session saw the same four verified Codex built-ins. Preflight rejected a sample named SKILL.md as an extra skill before inference. The fixtures use source.md instead. Manual grading used responses and disposable workspaces. The traces leave some built-in activations unverified. No criterion depends on proving built-in activation.

The cases cover first responses and planning. They cannot establish discovery, multi-turn delegation, actual cross-skill handoffs, script safety, licensing, packaging, installation, complete static validation, repairs, post-approval records or change impact. No nested inference ran. Live isolation, grader controls, scheduling across models, retries, replay integrity, archiving and historical comparisons inside a proposed benchmark remain untested. Retain those instructions. No case ID matches the five previous archives. This baseline cannot measure the effect of edits.

Codex reported 381,656 input tokens including 344,377 cached input tokens and 4,549 output tokens across the eight attempts.
