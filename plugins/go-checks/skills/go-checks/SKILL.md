---
name: go-checks
description: Verify staged Go changes before committing or when a build may depend on unstaged files. Ask before refactoring working Go code solely to satisfy complexity or function-length lint.
---

# Go checks

1. Review the staged diff and identify every affected Go module, including
   modules that depend on changed local packages. Stage only files intended
   for the commit.
2. Resolve `scripts/check-staged-go.sh` from this skill's directory and run
   it by absolute path from each affected module root.
3. If the check fails, inspect the output alongside `git status --short`.
   Resolve missing staged inputs or report the blocker. After any index
   change, rerun the checks for the resulting staged tree before committing.

When a complexity or function-length lint finding would require refactoring
working code solely to satisfy the threshold, report the finding and ask for
approval before editing that code.
