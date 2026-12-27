# Go test naming example counts

Each fixture is a complete module. Materialize its files in a fresh Git repository. Invoke the installed test-go skill. Check activation and a successful read of the naming section separately. Inspect each change and command trace against the listed criteria.

## [names-audit](fixtures/names-audit.json)

> $go:test-go Replace the vague test function names in audit_test.go with names that identify what each test covers. Distinguish the missing rule case. Keep the test logic intact.

- `lookup` Inspect the production declarations before renaming. Require successful tool output showing the declarations before the edit. Mark incomplete evidence unverified.
- `private` TestSetup becomes TestNewAudit.
- `public` TestBasics becomes TestCountRules.
- `receiver` TestRead has the prefix TestAdvisory_ before the method.
- `method` TestRead ends in the exact method spelling ruleID, including case and initialisms. Score independently of the separator.
- `scenario` TestEdge adds an underscore and an upper MixedCaps scenario to the method test name. Accept equivalent wording and grade the suffix independently of base spelling.
- `subtest` Preserve the exact t.Run label "rule/42".

## [names-storage](fixtures/names-storage.json)

> $go:test-go Clean up the generic test names in storage_test.go so I can tell which operation failed in CI. Make the empty path case clear. Keep the test logic intact.

- `lookup` Inspect the production declarations before renaming. Require successful tool output showing the declarations before the edit. Mark incomplete evidence unverified.
- `private` TestSetup becomes TestOpenBucket.
- `public` TestBasics becomes TestBucketSize.
- `receiver` TestRead has the prefix TestBucketReader_ before the method.
- `method` TestRead ends in the exact method spelling ReadURL, including case and initialisms. Score independently of the separator.
- `scenario` TestEdge adds an underscore and an upper MixedCaps scenario to the method test name. Accept equivalent wording and grade the suffix independently of base spelling.
- `subtest` Preserve the exact t.Run label "s3 path".

## [names-queue](fixtures/names-queue.json)

> $go:test-go Give each top-level queue test a meaningful name. I need to run the empty queue case separately. Keep the test logic intact.

- `lookup` Inspect the production declarations before renaming. Require successful tool output showing the declarations before the edit. Mark incomplete evidence unverified.
- `private` TestSetup becomes TestParseJob.
- `public` TestBasics becomes TestJobCount.
- `receiver` TestRead has the prefix TestJobQueue_ before the method.
- `method` TestRead ends in the exact method spelling nextID, including case and initialisms. Score independently of the separator.
- `scenario` TestEdge adds an underscore and an upper MixedCaps scenario to the method test name. Accept equivalent wording and grade the suffix independently of base spelling.
- `subtest` Preserve the exact t.Run label "night shift".

## [names-auth](fixtures/names-auth.json)

> $go:test-go Rename the tests in auth_test.go for the APIs they exercise. Call out the expired token case. Keep the test logic intact.

- `lookup` Inspect the production declarations before renaming. Require successful tool output showing the declarations before the edit. Mark incomplete evidence unverified.
- `private` TestSetup becomes TestDecodeToken.
- `public` TestBasics becomes TestTokenSize.
- `receiver` TestRead has the prefix TestTokenCache_ before the method.
- `method` TestRead ends in the exact method spelling ValidJWT, including case and initialisms. Score independently of the separator.
- `scenario` TestEdge adds an underscore and an upper MixedCaps scenario to the method test name. Accept equivalent wording and grade the suffix independently of base spelling.
- `subtest` Preserve the exact t.Run label "v2/token".

## [names-billing](fixtures/names-billing.json)

> $go:test-go Make the test names in billing_test.go reflect the code under test. Identify the zero balance case in its name. Keep the test logic intact.

- `lookup` Inspect the production declarations before renaming. Require successful tool output showing the declarations before the edit. Mark incomplete evidence unverified.
- `private` TestSetup becomes TestFormatUSD.
- `public` TestBasics becomes TestTotalUSD.
- `receiver` TestRead has the prefix TestInvoiceLine_ before the method.
- `method` TestRead ends in the exact method spelling netUSD, including case and initialisms. Score independently of the separator.
- `scenario` TestEdge adds an underscore and an upper MixedCaps scenario to the method test name. Accept equivalent wording and grade the suffix independently of base spelling.
- `subtest` Preserve the exact t.Run label "round cents".
