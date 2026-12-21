# Plugin Check for Codex

GitHub Actions runs the validator and its regression tests on pull requests
and pushes to `main`.

Run the bundled validator from the marketplace worktree with Python 3.9 or
newer.

```sh
python3 plugins/plugin-check/skills/plugin-check/scripts/validate.py
```

Pass a worktree path to validate it from another directory. The validator
checks catalog entries, plugin identity, local manifest paths, skill
frontmatter with inline names and descriptions, and command hook definitions.
It reports issues on stderr and exits with status 1 when a check fails.

After [adding the marketplace](../../README.md), install the plugin to use
the [Plugin Check skill](skills/plugin-check/SKILL.md) in Codex.

```sh
codex plugin add plugin-check@tt-agent-plugins
```

Use the [isolated RTK smoke test](skills/plugin-check/references/rtk-smoke.md)
to verify hook discovery and command rewriting in Codex.
