<!-- qa-skills example 2.11.0 -->
# Example: bug report

```markdown
# Login: account is not locked after 5 wrong passwords

- Severity: major
- Priority suggestion: P1
- Module: authentication
- Environment and build: test, commit 1a2b3c
- Reported by and date: tester, 2026-12-31
- Test case / spec: TC-LOGIN-009, login spec line 4
- Reproducibility: always (3/3)
- Regression: unknown

## Impact
Every account can be guessed without limit.

## Steps
1. Create a user with password P.
2. POST /login with a wrong password 5 times.
3. POST /login with P.

## Expected
Step 3 is rejected because the account is locked.

## Actual
HTTP 200 with the user id.

## Evidence
3-output/evidence/api-check.json; users.failed = 5

## Workaround
none known

## Observed technical detail
users.failed reaches 5; no request is rejected because of it.

## Suspected cause (unconfirmed)
The login handler does not read the counter.
```
