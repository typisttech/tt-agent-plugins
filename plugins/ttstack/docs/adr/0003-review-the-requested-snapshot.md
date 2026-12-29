# Separate the thread root from the review snapshot

A thread launched in a workspace containing many repositories can start
outside the intended project. Changing directory in one shell leaves the
next shell's starting point unchanged. Start the thread in the main
checkout and give the reviewer the exact directory to inspect and test.

A clean checkout at the requested commit can serve both roles while it
remains stable. A different commit, concurrent edits or a partial change
requires isolation. The extra checkout costs time and disk space but lets
the reviewer test staged content without an unstaged fix hiding a defect.

The [capture commands](../../skills/independent-review/references/round.md#prepare-the-target)
preserve binary contents and standard path prefixes. External diff tools
and text conversion can produce empty patches. Omitting path prefixes can
make a patch impossible to apply. The snapshot test applies both staged
and pending patches to the base and compares the resulting bytes.
