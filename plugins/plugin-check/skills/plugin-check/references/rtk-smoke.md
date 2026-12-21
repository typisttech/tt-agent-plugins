# Isolated RTK smoke test

Run from the worktree root with Codex and an existing RTK binary on PATH.
Codex needs a writable temporary home outside the system temporary directory
so it can create its shell helpers.

```sh
(
  set -eu
  checkout="$PWD"
  rtk hook codex --help
  smoke=$(mktemp -d "$HOME/tt-plugin-smoke.XXXXXX")
  trap 'rm -r -- "$smoke"' EXIT
  mkdir "$smoke/codex" "$smoke/repo" "$smoke/rtk"
  printf '%s\n' 'cli_auth_credentials_store = "file"' > "$smoke/codex/config.toml"
  git -C "$smoke/repo" init -q
  cd "$smoke/repo"

  smoke_codex() {
    env CODEX_HOME="$smoke/codex" RTK_CONFIG_DIR="$smoke/rtk" \
      RTK_DB_PATH="$smoke/rtk/history.db" codex "$@"
  }

  smoke_codex plugin marketplace add "$checkout"
  smoke_codex plugin add rtk@tt-agent-plugins
  smoke_codex
  smoke_codex
)
```

1. In the first session, authenticate if prompted, trust the scratch repository
   if prompted, then open `/hooks`. Review and trust the RTK `PreToolUse`
   hook for `Bash` with command `rtk hook codex`. Exit the session.
2. In the second session, ask Codex to run `git status` exactly. The execution
   log should show `rtk git status`. Exit to remove the scratch repository,
   plugin cache and temporary Codex settings.
