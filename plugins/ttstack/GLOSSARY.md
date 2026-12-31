# ttstack

A change can pass every check and still behave incorrectly. ttstack distinguishes
the evidence about a change from the judgment a reviewer makes about it.

## Language

### Scope and evidence

**Review target**:
The change the user wants assessed, including its comparison point and any limits on files or edits.

**Review snapshot**:
The exact contents selected for a **Review target** at the time of assessment.
Two snapshots of the same file can differ when only some edits are in scope.

**Verification**:
The collection and assessment of check results for specific inputs.

**Verification gap**:
An unanswered question about behavior that the available evidence cannot settle.

### Roles and rounds

**Parent**:
The agent accountable for the task, including the combined result of delegated work.

**Independent review**:
An assessment by a reviewer who forms an initial judgment without the implementer's reasoning or previous reviewers' conclusions.

**Review round**:
One **Independent review** of a **Review snapshot**, including any comparison with earlier findings.

**Focused recheck**:
A follow-up limited to specified findings or corrections. Its conclusions cover only the work examined.

### Findings

**Finding**:
A specific issue raised by a reviewer. The same issue can recur in another **Review round** even if its location or severity changes.

**Disposition**:
The **Parent**'s current decision or progress on a **Finding**. A fix can exist before a reviewer confirms it.
_Avoid_: Severity

**Clean review**:
A completed **Independent review** with passing applicable checks, independent confirmation of fixes and no unresolved in-scope defect or material **Verification gap**.
Optional suggestions can remain.

### Coordination

**Effort**:
A group of dependent changes that the **Parent** coordinates toward one outcome.
Each change has its own review target and publication state.

**Reviewed tree**:
The complete file contents and modes of a **Review snapshot** that passed a
**Clean review**. A commit can preserve the reviewed tree while changing its history.
