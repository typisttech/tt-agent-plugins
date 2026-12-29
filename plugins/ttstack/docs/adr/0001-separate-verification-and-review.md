# Keep verification separate from independent review

A developer checking a local edit needs evidence without paying for another
reviewer. A reviewer needs to challenge assumptions even when every check
passes. Give each task a [separate skill](../../README.md#choose-the-scope)
so verification can run on its own and cannot start a review loop.

A reviewer can reuse results for equivalent inputs, commands, dependencies,
configuration and environment. A passing run on a different revision needs
evidence of equivalence. A failed check that also fails on the base still
belongs in the report.

Specialist skills can help interpret a change. Requiring them would prevent
a review in a repository without a language plugin. The reviewer can inspect
callers, tests and failure paths directly. If local policy requires an
unavailable skill, the parent reports the affected step as blocked.
