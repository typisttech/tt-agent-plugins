# Impact recovery

The original runner refused to launch 29 Astra candidate jobs after its read-only installation metadata fingerprint changed. Six setup retries also stopped before inference. The cached package tree still hashed to `6a2ac55bba417f2ca56e995935d22e21ae4985a645aea551edcbc24cab450e07`. The specific metadata change was not identified.

A new preparation moved the installation onto native temporary storage, revalidated every package and verified the same [cases](cases.md), environments and installation digests as the original run. It reused 135 completed results and launched only the 29 missing Astra jobs. All completed. The [full impact report](../20261231T153353Z-impact-1c5d/report.md) combines both archives.

[Replacement IDs](retries.csv) · [Results](results.csv) · [Responses and workspace changes](evidence.jsonl) · [Validation](static-1.md) · [Environment](environment.json)
