# RTK maintenance

Keep the Codex manifest at `.codex-plugin/plugin.json` and its `./hooks.json`
reference. RTK relies on Codex’s Bash `PreToolUse` hook to rewrite commands.
The Agent Plugins v1.0.0 hook is incompatible with that integration.

After changing the hook or manifest, follow the [RTK smoke test](README.md).
In a fresh Codex session with the hook trusted, verify that running
`git status` logs `rtk git status`.
