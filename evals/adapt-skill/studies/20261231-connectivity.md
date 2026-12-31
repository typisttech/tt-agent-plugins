# Connectivity smoke, 31 December 2026

Commit `67280df3c4443b9860769f4c49496ac8ce3d2224` and exploratory tree
`41e2e15d1fad40bce4ee40dbc3c31c7e8a7f567e` each completed the audience task
once per requested configuration. The single joint criterion required the
correct audience and an unchanged file. All four recorded passes had the same
answer. This checks connectivity only and supports no quality comparison.

The [retired audience case](../retired/cases.json) preserves the prompt,
criterion, fixture reference and hashes. It is ineligible as a holdout.

The local archive was available outside this checkout. Each ID identifies
`attempts/<id>.json` in the run alongside `report.md` and `results.csv`.
Tokens give cached input, uncached input and output. Actual settings were
unreported. No rescoring.

## 20261231T221905Z-4f54ee967191

| Configuration | Variant | Failed criteria | Tokens | Attempt |
| --- | --- | --- | --- | --- |
| gpt-6.2-sol low | Reference | None | 20893 2066 47 | 3a61b9f8908149b1901cd80a08bd5921 |
| gpt-6.2-sol low | Candidate | None | 20893 2065 48 | d7f28cadf919425f9a16763622a3dea7 |
| gpt-6.3-astra low | Reference | None | 16906 2142 49 | 94f07b7e10ea48e2995962eb34f84d11 |
| gpt-6.3-astra low | Candidate | None | 17034 2014 49 | a9fa471eff744a889b4d956a5f46af65 |
