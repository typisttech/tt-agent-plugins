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

Each plugin lives in its own directory under `plugins/` and has an entry in
[the marketplace catalog](.agents/plugins/marketplace.json).
