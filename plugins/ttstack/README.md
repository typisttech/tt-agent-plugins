# ttstack

Use `$ttstack:verify` to find out which checks pass. Use
`$ttstack:independent-review` for a fresh assessment of whether the change
meets its requirements. Either skill works without the other or a language plugin.

## Install

```sh
codex plugin marketplace add typisttech/tt-agent-plugins
codex plugin add ttstack@tt-agent-plugins
```

Independent review needs a local Codex CLI that can start and resume threads.
Your environment sets approval requirements. When you omit a model or
reasoning effort, the reviewer uses the environment's choice for that
setting, then the CLI default if the environment leaves it open.

## Choose the scope

| Request | What to expect |
| --- | --- |
| `$ttstack:verify` | Full verification and a report of failures and gaps. |
| "Run a quick check on the parser." | Focused checks on the affected behavior. |
| "Reproduce CI locally." | Local runs with applicable CI settings and a list of differences. |
| "Check only hosted CI for this commit." | Results for that commit without local execution. |
| "Review this patch." | An ordinary review. No second reviewer by default. |
| `$ttstack:independent-review` "Review only the staged parser change." | A fresh reviewer assesses that snapshot without editing the implementation. |
| "Fix this bug and open a PR." | The parent verifies the fix, gets an independent review and accounts for each finding. |
| "Explain F2. Fix only F1." | The parent limits implementation to the finding you selected. |

[Verification](skills/verify/SKILL.md) reports which checks ran, which results
still apply and what remains unverified. It leaves edits and publication to
the caller. A passing test run can miss a requirement the tests never cover.

[Independent review](skills/independent-review/SKILL.md) applies to behavioral
changes, bug fixes, public APIs, significant refactors and substantial tests.
Changes to CI, instructions, documentation or dependencies qualify when they
affect behavior. Mechanical edits skip independent review. You can override
the default with "Skip independent review" or "Stop after the first round."

A review can cover a pull request, branch, commit range, single commit or
selected files. For local work, "staged" means only the index. "Pending"
includes unstaged edits and relevant untracked files too. The reviewer
can run checks but leaves edits, commits and external comments to the parent.

## Coordinate dependent pull requests

Invoke `$ttstack:coordinate` explicitly. Name the repositories, dependencies
and publication limits. For example, "Prepare the API and client changes
in separate worktrees. Verify both and stop before committing."

The parent uses the local Codex CLI for implementation and fresh Astra
Medium subagents for independent review. Coordination needs Git, Python 3
and access to those agents. Use an authenticated `gh` for GitHub checks.
Standalone verification and review keep their usual model and scope rules.

To resume, give the parent the coordinating checkout and effort name.
The [coordination procedure](skills/coordinate/SKILL.md) keeps one
`coordinate/<effort>/state.json` under the Git common directory.
All linked checkouts share that record. Keep the worktrees and local logs
for recovery. Each repository still has its own branches and PR bases.

Run `python3 -B -m unittest discover -s evals/ttstack` from the repository
root to test snapshots and publication checks offline.

## Follow a finding across rounds

Suppose you stage a parser change that leaves trailing spaces in place,
then fix it without staging the fix. The working tree passes. A staged-only
review still tests the faulty version. The parent records the defect as F1.

If you authorize the correction, the parent marks F1 **Fixed** once the
revision includes it. A fresh reviewer assesses the revised snapshot before seeing
F1. The parent marks it **Verified** only after independent confirmation.
If the reviewer also finds a different defect, it gets a new ID. A focused
recheck of F1 says nothing about that second defect.

One [clean review](GLOSSARY.md#findings) of the final change suffices. After
two failed attempts at one fix, the parent reassesses the approach. After
three consecutive rounds with new actionable findings, it pauses for your
direction. A new review can expose a design problem that another small fix
would leave in place.

A severity such as P2 describes impact. A disposition such as **Deferred**
records a decision. A deferred in-scope defect still prevents a clean review.
The [reviewer instructions](skills/independent-review/references/reviewer.md)
define the severity levels and the evidence expected for each finding.

## Recover a review

If the reviewer stops, ask the parent to "Continue the interrupted review."
It resumes the existing thread and reports any remaining block. A launch
failure before a thread exists leaves nothing to resume. Partial output
cannot establish a clean review.

For standalone reviews the parent records thread links, targets and
dispositions in the conversation.
Keep those details when handing off a task. The plugin leaves worktrees and
investigation artifacts in place.

## Design decisions

- [Review terminology](GLOSSARY.md)
- [Keep verification separate from judgment](docs/adr/0001-separate-verification-and-review.md)
- [Keep finding history with the parent](docs/adr/0002-parent-owns-review-history.md)
- [Test the requested snapshot](docs/adr/0003-review-the-requested-snapshot.md)
- [Keep coordination local](docs/adr/0004-local-coordination.md)
