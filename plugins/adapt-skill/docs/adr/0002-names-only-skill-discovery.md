# Require names-only skill discovery in Codex benchmarks

Adapt Skill benchmarks require Codex to list skills by name and file path without descriptions. Descriptions give the model extra clues about which skill to select, so accepting both formats would make discovery results harder to compare. We exclude the older format reported in [issue #4](https://github.com/typisttech/tt-agent-plugins/issues/4) because stripping descriptions during verification cannot undo what the model saw.
