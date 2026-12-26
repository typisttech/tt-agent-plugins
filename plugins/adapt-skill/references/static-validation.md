# Static validation

Check the requested files or the edits just made. Preserve the destination's package format. Run no benchmark cases and leave files unchanged during validation.

Use `$plugin-eval:evaluate-skill` for individual skills and `$plugin-eval:evaluate-plugin` for supported bundles. Use `$plugin-eval:improve-skill` for findings only when revisions are requested. Follow the installed helpers' instructions for static checks only.

Check availability and format support before using each relevant helper, including its `plugin-eval` CLI. If the plugin, skill or CLI is missing or incompatible, warn the user by name, explain which check is affected and proceed with direct checks.

Cover these checks directly wherever helpers leave gaps.

- Check skill frontmatter, names, collisions and conflicting instructions.
- Resolve relative links, scripts and resource paths from the referring files. Check that each target exists.
- Validate manifests against the destination schemas. Resolve manifest paths from the plugin root and verify catalog entries against the package name and location.
- Label context cost estimates. Report any checks you could not complete and why.
