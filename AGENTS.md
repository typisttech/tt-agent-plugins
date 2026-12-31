# Plugin maintenance

Distribute plugins through this repository’s marketplace only. Skip the
[OpenAI directory submission workflow](https://developers.openai.com/plugins/deploy/submission).

For plugin terminology and design decisions, consult the [glossary map](GLOSSARY-MAP.md).

## Packaging

When adding a plugin or changing its layout or metadata, follow
[OpenAI’s packaging guide](https://developers.openai.com/plugins/build/plugins).
Use `plugins/<name>/` as the package root.

- **Default** — Use Agent Plugins v1.0.0. Set `$schema` in [`plugin.json`](https://agent-plugins.org/schemas/1.0.0/plugin.schema.json)
  and, when present, [`mcp.json`](https://agent-plugins.org/schemas/1.0.0/mcp.schema.json)
  to the linked schema URLs. Keep both files and `skills/` at the package root.
  Put OpenAI-specific manifest fields under `extensions["com.openai"]`.
- **RTK exception** — For changes affecting RTK, including repository-wide
  migrations, follow [RTK’s packaging and verification rules](plugins/rtk-codex/AGENTS.md).

## Evaluations

For `plugins/<name>/`, use the [repository evaluation directory](docs/adr/0001-keep-evaluations-outside-plugin-packages.md)
`evals/<name>/` for cases, fixtures and evaluation scripts. Save each run
under `evals/<name>/runs/<run-id>/`. This overrides plugin-local defaults
when adapting or benchmarking skills.

## Verification

- If `plugin-eval` is missing from `PATH`, use the active skill's path to
  locate the plugin root. Run the CLI entry point directly from source
  with the original arguments.
- When evaluating Adapt Skill itself, invoke the skill under test by name
  in each skill variant. Give baselines the same task without the invocation.
  See the [evaluation cases](evals/adapt-skill/cases.md).
- For each added, renamed or removed plugin, update the [marketplace catalog](.agents/plugins/marketplace.json)
  and [README](README.md). Check that each plugin has one listing in each,
  its directory and manifest names match the catalog name, and its catalog
  source points to `./plugins/<name>`.
- Validate each changed portable manifest or MCP configuration against its
  pinned schema. Resolve package paths from the plugin root and check that
  every referenced file or directory exists.
