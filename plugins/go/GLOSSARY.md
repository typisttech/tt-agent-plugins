# Go engineering

A Go request can span several workflows. Its scope determines which changes the caller has authorized.

## Language

**Go workflow**:
A part of a Go request with its own completion criteria, such as diagnosing a failure or testing a fix. One request can combine several workflows.
_Avoid_: Task-specific skill

**Mechanical modernization**:
An update to a current Go idiom that preserves the project's supported builds and observable behavior.
_Avoid_: Version upgrade

**Test rewrite**:
A change to how an existing test sets up, exercises or checks the behavior it protects. Formatting or renaming alone falls outside this definition.
_Avoid_: Any test edit
