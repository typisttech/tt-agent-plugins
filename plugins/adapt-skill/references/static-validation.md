# Static validation

Check the edited files or the exact staged skill variants for a benchmark. Preserve the destination's package format. Run no benchmark cases and leave files unchanged during validation.

Use `$plugin-eval:evaluate-skill` for individual skills and `$plugin-eval:evaluate-plugin` for supported bundles. Use `$plugin-eval:improve-skill` for findings only when revisions are requested. Follow the installed helpers' instructions for static checks only.

Check availability and format support before using each relevant helper, including its `plugin-eval` CLI. If the plugin, skill or CLI is missing or incompatible, warn the user by name, explain which check is affected and proceed with direct checks.

Cover these checks directly wherever helpers leave gaps. Record a verdict for each applicable group. Apply the exception below before aggregating verdicts. Any remaining failure fails its group. An incomplete required check leaves the group unverified. Record warnings and estimates separately. Never downgrade a failed check to a warning.

- **Skills** — Check skill frontmatter, names, collisions and conflicting instructions.
- **Resources** — Resolve relative links, scripts and resource paths from the referring files. Check repository-only documentation links in the source tree. Verify all skill instructions, scripts and runtime resources against the staged package when benchmarking.
- **Package** — For plugins, validate manifests against the destination schemas. Resolve manifest paths from the plugin root and verify catalog entries against the package name and location.
- Label context cost estimates. Report any checks you could not complete and why.

## Deferred token estimate for Adapt Skill

For this plugin's own `adapt-skill:benchmark-skill` only, retain the raw `plugin-eval` finding `deferred_cost_tokens-budget-high` in the report but exclude it from validation verdicts. The estimate includes Python source that can execute without loading it into model context. This exception covers no other skill or finding.

## Stop and ask the user

If any validation group fails or a required check remains unverified, pause the entire workflow, including any caller. This applies after edits and before benchmarking, even when the user delegated earlier editing decisions.

Name the affected skill or variant and check. Show the finding, explain what it blocks and summarize any edits already applied. Recommend a next step, ask how the user wants to proceed and wait for a reply. When a nested skill detects the failure, pass the findings to the outermost workflow so the user is asked once.

Leave files as they are. Do not automatically repair or revert edits, drop a variant, fall back to static review or launch any jobs. After an authorized correction, repeat validation on the updated files before resuming. A benchmark plan still requires passing validation for every non-baseline variant.
