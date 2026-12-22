# Compare behavior

Use the saved cases or derive missing cases in memory. Pin the upstream revision and the candidate. Review third-party code before allowing it to run. Use disposable fixtures without secrets or external side effects.

Resolve the requested Astra and Sol model IDs and each model's lowest supported effort from the active runtime. Record the actual IDs and effort. Light and low refer to the same target here. Report unavailable configurations instead of substituting another model.

For each model, run every prompt in fresh, isolated Codex sessions with identical fixtures and unrelated skills. Change only the available target skills across three runs.

1. Remove both upstream and adapted skills for the baseline.
2. Enable only the upstream version of the target skills.
3. Enable only the adapted version of the target skills.

Verify the exposed skill list before each run. For discovery cases, use natural prompts without skill names or injected skill bodies. Check the trace for the skill actually loaded. Mark discovery unverified if the runner cannot reproduce Codex discovery or expose the trace.

Score outputs against the same observable criteria. Report failures per case, model and variant, including unwanted activations. Record token counts only from observed usage. A usage-only harness cannot verify selection or task quality.

Investigate regressions on either model. Repeat ambiguous cases before attributing a difference to an edit. Recommend the smallest correction that restores the missing behavior without reinstating rejected preferences. In `--benchmark-only` mode, report findings without editing the skills.
