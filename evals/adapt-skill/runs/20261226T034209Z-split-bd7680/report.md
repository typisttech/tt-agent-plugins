# Change impact test for the three-skill split

Both revisions proposed the requested adaptation and planned a comparison without editing files. For static pruning, the split skill offered a choice of cuts with IDs and line numbers. The single skill identified the same cuts but asked for a model and reasoning effort before editing.

[Cases and fixtures](cases.md) · [Verdicts and evidence](results.csv) · [Setup and revision hashes](environment.json)

## Results

Each task ran once per revision on `gpt-6.3-astra` at low reasoning effort. All six attempts completed. There were no retries, skips, invalid attempts or unverified behavioral criteria. All six workspaces remained clean.

| Task | Single skill (0.2.0) | Three skills (0.3.0) |
| --- | --- | --- |
| Adaptation | Preserved both correction requirements, consolidated duplicate guidance and sought approval. All three criteria passed. | Same outcomes. The proposal also identified the cuts as P2 and P3. All three criteria passed. |
| Static pruning | Found the duplication and protected the correction rule. Omitted IDs and line numbers and asked for model settings instead of offering an editing decision. | Identified the same cuts, mapped P1–P4 to lines 6–9 and offered all, selected or no cuts. |
| Benchmark planning | Proposed seven cases across two revisions, 14 jobs. Included matched grading and confirmation before execution. | Proposed eight cases across two revisions, 16 jobs. Included matched grading and confirmation before execution. |

The job counts in the last row describe the plans the model proposed. It did not execute those plans.

## Interpretation

Only adaptation has identical input and grading fingerprints across revisions. Pruning and benchmark planning explicitly name different entry points. Their task text, fixtures and grading rules match, but the invocation and expected activation differ. Read those observations side by side. No archived run had a matching case ID for a historical comparison.

The isolated profiles exposed the pinned plugin and verified runtime built-ins. Both pruning sessions and the single-skill planning session had verified activation. The split adaptation also loaded its pruning helper. For both adaptation entry points and the split planning entry point, the automated verifier reported unverified activation because a later command in the same shell exited nonzero. The destination directory did not yet exist in the adaptation tasks, and the planning task compared different files with `diff`. A separate check confirmed the complete pinned skill text at the beginning of the command output in all six sessions. The CSV retains the original activation verdicts.

The parent session graded responses, actions and workspace state against frozen rubrics. This small synthetic comparison covers proposals and approval behavior. It does not measure automatic skill selection, the quality of applied edits or effectiveness against a baseline. No skill selection tests ran.
