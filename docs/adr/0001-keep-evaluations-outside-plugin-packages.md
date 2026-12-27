# Keep evaluations outside plugin packages

`codex plugin add` copies the entire plugin directory, including evaluation cases, grading criteria and past results. We keep evaluations in `evals/<name>/` at the repository root so maintainers can version them alongside the plugin without distributing them to users or exposing answers to the skill under test.
