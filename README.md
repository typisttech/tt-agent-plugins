# Typist Tech Agent Plugins

Add the `tt-agent-plugins` marketplace from GitHub.

```sh
codex plugin marketplace add typisttech/tt-agent-plugins
```

| Plugin | Purpose |
| --- | --- |
| [RTK](plugins/rtk/) | Condense shell output to save context tokens. |
| [Plugin Check](plugins/plugin-check/) | Validate local Codex plugins and smoke-test RTK. |

Each plugin lives in its own directory under `plugins/` and has an entry in
[the marketplace catalog](.agents/plugins/marketplace.json).
