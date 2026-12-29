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
| [ttstack](plugins/ttstack/) | Verify repository changes and coordinate independent reviews. |

See the [glossary map](GLOSSARY-MAP.md) for plugin terminology and design decisions.
The [marketplace catalog](.agents/plugins/marketplace.json) lists installation paths.

For Adapt Skill, install [Skill Creator](https://github.com/openai/codex/tree/main/codex-rs/skills/src/assets/samples/skill-creator) for writing skills, [Plugin Creator](https://github.com/openai/plugins/tree/main/.agents/skills/plugin-creator) for packaging, and [Plugin Eval](https://github.com/openai/plugins/tree/main/plugins/plugin-eval) for static checks. All three are optional.
