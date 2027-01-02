<!-- qa-skills example 2.10.0 -->
# Example: daily report

Summary: login API tested; lock after 5 failures does not work, so login should not ship as is.

| Total | Passed | Failed | Flaky | Blocked | Not run |
|---|---|---|---|---|---|
| 14 | 8 | 1 | 0 | 5 | 0 |

| Bug | Severity | Status |
|---|---|---|
| Account not locked after 5 failures | major | new |

Blockers: 5 cases wait for BA answers Q1 to Q5 since 2026-12-30.
Tomorrow: retest after fix; automate TC-LOGIN-001 to 007.
