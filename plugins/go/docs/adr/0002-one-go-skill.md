# Combine seven Go workflows in one skill

Fixing a shutdown race can involve debugging, implementation and regression testing in one request. Starting with Go 0.3.0, [`$go:go`](../../skills/go/SKILL.md) replaces all seven skill names so callers can describe the whole task without choosing a primary workflow. Keep design, implementation, review, testing, debugging, optimization and modernization together, with ten topic guides available as needed.

## What stays distinct

A request to diagnose the race leaves files unchanged. A request to fix it also calls for regression coverage and verification. Removing exclusions between workflows lets them work together while preserving each workflow’s completion criteria. Prose-only edits, general specification reviews and release work remain outside the skill.

## What changed in 0.3.0

| Approved changes | Decision |
| --- | --- |
| C1, C3, C4 | Use one description. Remove routing between former skill names and exclusions that only separated those skills. |
| C2, C5 | Read project rules once and share guide links by topic. |
| C6, C7, C8 | State verification, read-only scope and bug reproduction rules once. Keep task-specific safeguards such as checking suspected races before edits. |

Saved prompts that name a retired skill need to switch to `$go:go`. A single task now loads more instructions, even though the combined text is shorter than the seven original files together. We tightened the wording and kept the topic guides separate to limit that cost.

## Evaluation scope

For this change we chose static review and validation only. The target configurations were `gpt-6.2-sol` and `gpt-6.3-astra`, both at low reasoning effort. We retained the [evaluation cases](../../../../evals/go/cases.md) and separated skill selection from workflow behavior. We ran no pruning baseline or behavioral comparison, so the effect on either model remains unmeasured.
