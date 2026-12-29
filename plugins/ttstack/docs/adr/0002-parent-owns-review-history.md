# Keep finding history with the parent

Resuming the same reviewer for every revision preserves useful evidence
but can keep attention on the original diagnosis. Starting over without a
record makes it easy to lose a finding or count it twice. The parent owns
stable finding IDs and gives each fresh reviewer two phases when prior
findings exist.

1. Share requirements, the exact target, neutral tools and check results.
   Let the reviewer form an independent assessment.
2. Resume that reviewer with earlier findings and reproductions. Ask which
   fixes hold and reconcile overlapping reports by defect.

This delays earlier conclusions without hiding regression tests already in
the repository. An interruption or a question about a specific reproduction
benefits from the same thread's context. A substantive revision earns a
fresh assessment.

The [parent](../../GLOSSARY.md#roles-and-rounds) waits for the final report.
A thread ID proves only that a thread started. The parent can explain why
it rejected a finding, seek a decision on intended behavior or report a
block. The reviewer stays read-only even when the parent can edit or publish.
