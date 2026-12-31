---
name: api-sql-testing
description: Design API tests combined with SQL verification. Use when testing backend logic, validating database state, creating independent test data, or covering business rules without the UI.
---

# API + SQL Testing

Verify business logic and data at the API and database layers. This is usually faster and more stable than UI tests for the same checks.

## When to use
- Validating backend rules early
- Creating and cleaning test data
- Confirming that API responses match actual database state
- Covering error codes and edge cases efficiently

## Standard flow
1. Call the API to perform an action or create data.
2. Query the database to confirm the expected state.
3. Assert both the API response and the database result.
4. Clean up via API (preferred) or SQL.

## Example
```typescript
const user = await userApi.createUser({ email, password });

const rows = await sql.query(
  'SELECT status FROM users WHERE email = $1',
  [user.email]
);
expect(rows[0].status).toBe('active');

await userApi.deleteUser(user.id);
```

## Best practices
- Prefer API helpers for setup and teardown.
- Always use parameterized queries.
- Keep SQL helpers reusable across tests.
- Cover both success and error paths at the API level.
- Make data independent so tests can run in parallel.
