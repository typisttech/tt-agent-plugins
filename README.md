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

Run `mise run check` with Git and Python 3.11 or later. Run `mise run check:pruning` for pruning policy and offline behavior tests or `mise run check:docs` for documentation durability. Review ambiguous references and approval decisions by hand.
