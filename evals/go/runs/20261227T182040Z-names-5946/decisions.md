# Applied naming changes

The [recommendations](recommendations.md) preceded the [example comparison](../20261227T182913Z-name-examples-5946/report.md). The user selected a shared reference and requested the shortest version passing every check on both models.

- P1. Added [top-level test names](../../../../plugins/go/references/testing.md#top-level-test-names) to the existing testing guide. Updated `test-go`, `write-go` and `review-go` to point there. The final pointers link to the file once. The benchmark snapshots also linked to the heading, which Plugin Eval interpreted as a missing file. The final link wording did not receive another live run.
- P2. Kept one method example after the comparison. The initial proposal used three. The final section matches the [one-example version](../20261227T182913Z-name-examples-5946/variants/1.md) byte for byte.
- P3. Kept all naming rules, repository precedence, declaration lookup and subtest preservation.

The section takes 9 lines and 604 characters, about 151 tokens at four characters per token. Compared with the supplied 20 lines, this saves 11 lines and about 76 tokens before accounting for the pointers.
