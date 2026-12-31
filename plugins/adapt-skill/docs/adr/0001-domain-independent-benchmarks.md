# Keep benchmark infrastructure independent of the evaluated domain

> [ADR 0004](0004-grade-benchmark-outcomes.md) supersedes the session verification requirement. The domain boundary still applies.

Go evaluations exposed recurring problems with environment setup and evidence collection that also affect writing, review and agent workflows. Adapt Skill owns isolation, execution and session verification, while the evaluated plugin owns the tasks, required capabilities and grading rules. This requires explicit configuration for each workflow, but lets maintainers add domains without changing the shared runner or granting every benchmark access to the same tools.
