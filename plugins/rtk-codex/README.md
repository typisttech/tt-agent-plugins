# RTK for Codex

Install [RTK](https://github.com/rtk-ai/rtk) and make sure `rtk hook codex --help`
works on the PATH Codex uses. The plugin uses the installed binary.

If you previously ran `rtk init --codex`, run `rtk init --codex --uninstall`
to remove that integration before enabling the plugin. This avoids running
the hook twice. Skip this step for a fresh installation.

After [adding the marketplace](../../README.md), run

```sh
codex plugin add rtk-codex@tt-agent-plugins
```

Open Codex, review and trust the RTK hook in `/hooks`, then start a new session.

- `PreToolUse` passes Bash commands to `rtk hook codex`, which rewrites supported commands.
- Codex can load the [RTK skill](skills/rtk/SKILL.md) on demand when output appears incomplete or inconsistent.

Ask Codex to run `git status` in a repository. The execution log should show
`rtk git status`.
