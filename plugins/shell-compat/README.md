# Shell Compat for Codex

Shell Compat catches commands like `cat dir/{a,b}.md` when the hook runs under
a shell such as dash that passes the list as one literal argument. The hook
blocks the call and shows how to retry with explicit paths.

The check covers plain, unquoted comma lists in standalone file commands such
as `cat`, `ls`, and `cp`. Quote a path to pass its braces literally. Use
`bash -lc 'cat dir/{a,b}.md'` when you want Bash expansion.

Make sure `python3` is on Codex's PATH. After [adding the marketplace](../../README.md), run

```sh
codex plugin add shell-compat@tt-agent-plugins
```

Open Codex, review and trust the hook in `/hooks`, then start a new session.

Run the fixtures from the repository root with Python 3, dash, and Bash on PATH.

```sh
python3 plugins/shell-compat/tests/test_hook.py
```
