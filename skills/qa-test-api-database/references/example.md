<!-- qa-skills example 2.11.0 -->
# Example: login

1. `qa/features/login/2-process/api-check.json` from `assets/api-check.json`.
2. `QA_PASSWORD` set in the shell, `BASE_URL` in the profile.
3. Run `api_check.py ... --base-url-env BASE_URL --out qa/features/login/3-output/evidence/api-check.json`.

Output:

```text
PASS TC-LOGIN-001
FAIL TC-LOGIN-009
  status 200, expected 401
```

4. Verify with `sql/verify-failed-count.sql`: `SELECT failed FROM users WHERE email = %s`.
5. TC-LOGIN-009 goes to a bug report with the transcript and the row value.
