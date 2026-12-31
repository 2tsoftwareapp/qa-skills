---
name: api-sql-testing
description: Design API tests combined with SQL verification. Use when testing backend logic, validating database state, creating independent test data, or covering business rules without the UI.
---

# API + SQL Testing

Verify business logic and data at the API and database layers. This is usually faster and more stable than UI tests for the same checks.

## Core Rules
1. Prefer API + SQL verification over UI whenever the same logic can be checked without the UI.
2. Always use parameterized queries.
3. Prefer API helpers for data setup and teardown.
4. Make test data independent so tests can run in parallel.
5. Cover both success and error paths at the API level.

## Tools

Executable tools live in `.agents/tools/`:

| Tool | Purpose |
|------|---------|
| `.agents/tools/sql_query.py` | Run parameterized SQL |
| `.agents/tools/api_create_user.py` | Create user via API |
| `.agents/tools/api_delete_user.py` | Delete user via API |

Install dependencies:
```bash
pip install -r .agents/tools/requirements.txt
```

Example invocation:
```bash
python .agents/tools/sql_query.py "SELECT id, email FROM users WHERE email = %s" '["test@example.com"]'
python .agents/tools/api_create_user.py '{"email":"test@example.com","password":"Pass123!"}'
```

## Standard Flow
1. Call the API to perform an action or create data.
2. Query the database to confirm the expected state.
3. Assert both the API response and the database result.
4. Clean up via API (preferred) or SQL.

## Reflection Checklist
- [ ] Is the same logic verified via API + SQL instead of UI where possible?
- [ ] Are all queries parameterized?
- [ ] Is data created and cleaned up independently?
- [ ] Are both success and error cases covered?
- [ ] Can this test run in parallel with others?

## Anti-patterns
- Hard-coded SQL with string concatenation
- Shared or persistent test data that causes collisions
- Only testing the happy path
- Cleaning up only in the UI or not cleaning up at all
