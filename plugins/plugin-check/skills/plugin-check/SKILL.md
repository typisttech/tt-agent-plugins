---
name: plugin-check
description: Validate changes to the tt-agent-plugins marketplace or smoke-test the RTK plugin in an isolated Codex session.
---

# Plugin Check

1. Locate the worktree's `.agents/plugins/marketplace.json`. Run
   `python3 scripts/validate.py WORKTREE` using the script beside this skill
   and the absolute worktree path. Resolve the script relative to this skill
   directory, even when Codex loaded the skill from its plugin cache.
2. Review every diagnostic and rerun after authorized fixes. Report the
   validator's exit status and any remaining errors.
3. For an RTK runtime check, follow the [isolated RTK smoke test](references/rtk-smoke.md).
   Record whether Codex discovered the hook and whether the execution log
   showed the rewrite.
