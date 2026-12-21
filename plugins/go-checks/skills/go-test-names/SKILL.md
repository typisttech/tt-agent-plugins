---
name: go-test-names
description: Apply the Typist Tech naming convention when writing, renaming, or reviewing top-level Go test functions in *_test.go files.
---

# Go test names

Follow explicit repository conventions first. Otherwise, look up the declaration
under test and build the name from it.

- Function — use `TestFunction`. Capitalize the first letter of an unexported
  function, as in `newAudit` → `TestNewAudit`.
- Method — use `TestType_method`. Capitalize the receiver type's first letter
  and copy the method name exactly, including initialisms. For example,
  `advisory.ruleID` → `TestAdvisory_ruleID` and
  `advisorySeverity.String` → `TestAdvisorySeverity_String`.
- Scenario — append an uppercase MixedCaps suffix after an underscore, as in
  `TestNewReport_InvalidLock` or `TestRawAdvisories_normalize_Error`.

Keep existing subtest names unchanged when renaming top-level tests.
