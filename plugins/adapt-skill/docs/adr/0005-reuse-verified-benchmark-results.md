# Reuse verified benchmark results from an approved archive

A benchmark runs fresh by default. With explicit authorization, baseline and
impact evaluations can instead use verified verdicts from a selected archive.
Match the frozen case and grader inputs, model configuration, installation,
runtime conditions and repetition. Keep the original attempt and timestamps
in the report. Resolve gaps in a separately confirmed run so selecting an
archive never authorizes inference.

The runner grades the final response and resulting workspace together during
the original attempt. Reuse those judgments with their supporting evidence.
Archives without the information needed to verify compatibility remain
available for historical reference. This extends the fresh-attempt rule in
[ADR 0004](0004-grade-benchmark-outcomes.md) while preserving its grading
boundary.

Report behavioral verdicts alongside cached input, uncached input and output
counts. Attribute historical usage to the original attempt and keep it apart
from current usage and static instruction-size estimates. A missing count
does not invalidate a behavioral verdict.
