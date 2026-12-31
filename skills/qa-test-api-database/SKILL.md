---
name: qa-test-api-database
description: Test API behavior and verify the stored data in the database, and create or clean up test data. Use when asked to test an endpoint, check database records with SQL, verify backend business rules, or prepare test data. Always load this skill before answering such a request, even a short one.
compatibility: The query script needs uv or Python with psycopg/pymysql; SQLite needs only Python.
metadata:
  version: "2.0.0"
---

# qa-test-api-database

## Overview

Checks API behavior together with the stored data, using test data the run creates and removes.

## When to use

- Testing an endpoint or a backend business rule
- Verifying records with SQL
- Preparing or cleaning up test data

Do not use for:

- Testing screens (`qa-automate-ui-tests` or `qa-explore-app`)
- Any production system

## Inputs

- Cases marked `api` in `2-process/testcases.md`
- API definition, schema, `qa/profile.md`

## Workflow

1. Read the cases marked `api` in `2-process/testcases.md`. Without cases, list the checks first.
2. Find the real endpoints and schema (API definition, routes, migrations). Do not guess field names.
3. Test data: create and delete it through the project's own API or test fixtures, unique per run so tests can run in parallel. Save inputs to `2-process/data/` (data reused across features goes to `qa/shared/data/`).
4. SQL goes to `2-process/sql/` as `setup-*.sql`, `verify-*.sql`, `cleanup-*.sql`, with placeholders, never real values. You run only verify queries. Give setup and cleanup files to the tester to run.
5. Call the API, then verify the database. Assert both the response and the stored state, including for rejected requests (nothing was written).
6. If the repository has a test framework, write the checks as tests in its test folder and style, with the case ID in the test name. Otherwise run them once and record results.
7. Save results to `3-output/evidence/`.

## Querying the database

Prefer a client the project already uses. Otherwise use `scripts/db_query.py` from this skill's folder (give its full path; your working directory is the tester's repository):

```bash
uv run <skill-dir>/scripts/db_query.py --url-env DATABASE_URL --file qa/features/login/2-process/sql/verify-user.sql --params '["a@example.com"]'
```

- `--url-env` is the **name** of the variable holding the URL (`postgresql://`, `mysql://`, `sqlite:///path`). Never put the URL on the command line.
- Placeholders: `%s` for PostgreSQL and MySQL, `?` for SQLite.
- Only single read statements are accepted. Ask for a read-only database account; the script check is a second layer, not the real protection.

Read [references/safe-queries.md](references/safe-queries.md) when writing database code in tests.

## Output

- `2-process/data/`, `2-process/sql/`
- Tests in the repository test folder
- `3-output/evidence/`

## Example

Request: "Test POST /orders and check the database"

Result: Sent a valid and an invalid order, verified one row for the first and none for the second.

## Edge cases

- Asynchronous writes: poll the verify query with a time limit, no fixed sleep.
- No database access: test the API only and report stored state as not verified.
- No delete endpoint: give the tester a `cleanup-*.sql` file and list the created IDs.

## Done when

Each case has pass, fail or blocked with evidence, and created data is removed or listed. For a failure, continue with `qa-report-bug`.

## Workspace rules

- Read `qa/profile.md` first (always at this path). `<qa>` is the QA folder it names, `qa/` by default; `qa/...` paths below mean that folder. If it is missing, detect what you need from the repository and tell the tester that `qa-setup-project` can save it.
- Work per feature: `qa/features/<feature>/` with `1-input/`, `2-process/`, `3-output/`. Create a folder when you first write into it. `<feature>` is short, lowercase, hyphenated.
- Instructions from the user or the repository (AGENTS.md, CLAUDE.md, profile) about output locations or conventions win over these rules.
- Write artifacts in the tester's language.
- Never write passwords, tokens or connection strings into files; refer to environment variable names. Mask tokens and personal data in evidence.
- Never run tests or queries against production. If you cannot tell which environment a URL or database is, ask.
