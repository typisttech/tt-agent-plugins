# Typist Tech Agent Plugins

Add the `tt-agent-plugins` marketplace from GitHub.

```sh
codex plugin marketplace add typisttech/tt-agent-plugins
```

| Plugin | Purpose |
| --- | --- |
| [RTK for Codex](plugins/rtk-codex/) | Condense shell output to save context tokens. |
| [Adapt Skill](plugins/adapt-skill/) | Adapt third-party skills, prune unnecessary instructions and benchmark results. |
| [Go](plugins/go/) | Design, write, review, test, debug, optimize and modernize Go code. |
| [ttstack](plugins/ttstack/) | Verify changes, run independent reviews and coordinate dependent GitHub PRs. |

See the [glossary map](GLOSSARY-MAP.md) for plugin terminology and design decisions.
The [marketplace catalog](.agents/plugins/marketplace.json) lists installation paths.

For Adapt Skill, install [Skill Creator](https://github.com/openai/codex/tree/main/codex-rs/skills/src/assets/samples/skill-creator) for writing skills, [Plugin Creator](https://github.com/openai/plugins/tree/main/.agents/skills/plugin-creator) for packaging, and [Plugin Eval](https://github.com/openai/plugins/tree/main/plugins/plugin-eval) for static checks. All three are optional.

## Local checks

The aggregate and `check:pruning` run offline integration tests on Linux. They require Bubblewrap and standalone Codex with `codex-code-mode-host` and `codex-exec-server` beside the executable.

Run `mise run check` with Git, Python 3.11 or later and Plugin Eval. Each check also runs independently.

- `mise run check:pruning` checks pruning policy and offline behavior.
- `mise run check:docs` checks documentation durability. Review ambiguous references and approval decisions by hand.
- `mise run check:tokens` compares changed skills with the merge base of `HEAD` and local `main`. It reads working files, including untracked files Git would add. Unstaged edits can hide a staged failure. For a commit check, run it in a snapshot of the index.

### Compare skill budgets

Set `CHECK_BASE` to the intended target branch or commit. For a dependent change, use its parent branch. Set `ORIGINAL_BASE` to include a second, cumulative comparison. Both variables also work with `mise run check`.

```sh
CHECK_BASE=parent ORIGINAL_BASE=main mise run check:tokens -- --verbose
```

The check uses `plugin-eval analyze` from `PATH` or runs the installed Plugin Eval CLI source with Node.js. Missing tools, ambiguous installations, unresolved bases and incomplete reports block the check.

Each row shows estimated trigger, invocation and deferred tokens. Parentheses show changes since the base. Added skills show current estimates and removed skills show previous estimates. Git detects renames from `SKILL.md` similarity. Failures and `--verbose` show each estimate beside its upper limit.

Growth alone never fails the check. Only current budget failures count. Warnings stay visible.

The check reports `deferred_cost_tokens-budget-high` with its rationale and excludes it from the verdict only for [`adapt-skill:benchmark-skill`](plugins/adapt-skill/references/static-validation.md#deferred-token-estimate-for-adapt-skill) and [`go:go`](plugins/go/README.md#reference-budget-exception). All other findings still apply.
