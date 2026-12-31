# Accept Codex skill inventories with or without descriptions

> [ADR 0004](0004-grade-benchmark-outcomes.md) supersedes this inventory policy.

The runner accepts both names-only entries and the description-bearing entries reported in [issue #4](https://github.com/typisttech/tt-agent-plugins/issues/4). It checks each qualified name and resolved file path against the allowlist and verifies the pinned files. Descriptions remain visible to the model when Codex supplies them.

This replaces the names-only requirement used for skill discovery tests. Those tests depended on which clues the model saw when choosing a skill. Keep the Codex build fixed across matched jobs.
