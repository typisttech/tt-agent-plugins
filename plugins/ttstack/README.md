# ttstack

Install from the [Typist Tech marketplace](../../README.md).

```sh
codex plugin add ttstack@tt-agent-plugins
```

| Request | What to expect |
| --- | --- |
| `$ttstack:verify` | Run applicable checks and report failures and coverage gaps. |
| “Run quick verification on the parser.” | Run focused checks during development. |
| “Reproduce CI locally.” | Compare local results with required CI jobs. |
| `$ttstack:independent-review` “Review the staged changes.” | Get a fresh assessment without editing the implementation. |
| “Fix this bug and open a PR.” | Verify the fix, get an independent review and account for each finding. |
| “Explain F2. Fix only F1.” | Refer to findings by stable ID within the task. |

Each skill works independently. A reviewer can use installed language skills.
Independent reviews require a local Codex CLI capable of starting and resuming
threads. The parent stays responsible for the final decision. Explicit scope,
model and review instructions take precedence over defaults.
