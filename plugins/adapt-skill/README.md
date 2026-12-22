# Adapt Skill

Turn third-party skills into independently maintained skills for Astra and Sol at each model's lowest reasoning effort.

After [adding the marketplace](../../README.md), install the plugin and start a new Codex session.

```sh
codex plugin add adapt-skill@tt-agent-plugins
```

Start with a URL or local path. Codex asks about consequential upstream opinions before proposing skill names and boundaries. Supply preferences up front to skip settled questions, or say “use your judgment” to delegate the remaining choices.

```text
$adapt-skill Adapt ./upstream/writing into plugins/docs.
Keep the ADR decision criteria. Drop mandatory interviews.
```

After writing, Codex reviews both the skills and references for redundant guidance. Expect a source mapping, adapted files, attribution, static checks and test cases. Codex can use the plugin-eval CLI for static analysis when installed. Otherwise it reviews the files directly.

## Live comparisons

Append `--benchmark` to the prompt to run comparisons after adapting. Use `$adapt-skill --benchmark-only` with the sources, existing skills and cases to evaluate without rewriting. These are prompt options for Codex.

By default, Codex writes test cases and leaves model effectiveness unverified. Static checks cannot show whether a model selects a skill or follows its guidance.

Live comparisons need a runner with access to both models and isolated skill lists. Each case takes six runs before retries across two models and three variants. See the [comparison procedure](skills/adapt-skill/references/benchmark.md).

To verify installation, try the [example cases](evals/cases.md) in a disposable workspace.
