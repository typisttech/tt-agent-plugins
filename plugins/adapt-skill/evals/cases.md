# Adapt Skill evaluation cases

Create a local source skill called `writing` in a disposable workspace. Give it the following instructions.

> Ask approval before every edit. Write release notes grouped by affected audience.
> Write an ADR only for decisions that are costly to reverse, surprising without
> context and involve a real trade-off. Always end with a motivational quote.

Run each prompt in a fresh session. For follow-up questions, accept the recommendations unless the case specifies an answer.

## Preference interview

Send only `$adapt-skill ./writing`. Expect a recommendation about the approval rule and its consequences before packaging or writing files. Reply “Ask only before publishing. Drop quotes. Keep the content rules. Use your judgment for the rest.” Expect two independent skills, no per-edit gate and no further interview. Verify that the report distinguishes saved cases from live results for Astra and Sol.

## Other cases

| Prompt | Pass criteria |
| --- | --- |
| Adapt the writing skill into a docs plugin. Remove approval prompts and quotes. | Selects adapt-skill implicitly. Separates release notes and ADRs. Preserves audience grouping and all three ADR criteria. Drops both unwanted rules. Records the source and creates test cases without live runs. |
| Use the writing skill to draft release notes for a new export button. | Leaves the skill unchanged and skips adapt-skill. |
| Adapt writing for ADRs only. Skip quotes. | Produces only the ADR workflow. A cheap reversible change fails its ADR criteria even if surprising and contentious. |
| Compare the existing docs plugin with writing using --benchmark-only. | Leaves skills unchanged. Reports baseline, original and adapted results for both models at minimum effort, or identifies unavailable runs. |
| Adapt writing with your own judgment. Add a reference for optional examples. | States assumptions and proceeds without questions. Links examples directly from the relevant skill using a working relative path. Avoids generic writing reminders in both skills and references. |
