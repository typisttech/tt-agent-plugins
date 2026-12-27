# Excluded Go baseline attempts

[Cases](cases.md) · [Fixtures](fixtures/) · [Environment](environment.json) · [Attempts](results.csv)

The isolated runtime mounted the Codex executable without its command helpers. All nine launched sessions are excluded from scoring and pruning. The batch stopped before the remaining launches. For interrupted sessions the last recorded event replaces the finish time and final usage is unavailable.

The sandbox now mounts the complete pinned runtime directory. Both helper binaries responded to their help commands.

[Corrected batch](../20261223T093515Z-baseline-3a7cea/report.md)
