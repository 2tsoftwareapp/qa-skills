---
name: api-sql-testing
description: Design and write API tests combined with SQL data verification. Use when testing backend logic, validating database state, creating independent test data, or checking business rules without UI.
---

# API + SQL Testing Skill

Test business logic at the API and database layer before or alongside UI tests.

## When to use
- Validating backend logic early
- Creating and cleaning test data
- Verifying data consistency (API vs DB)
- Banking / Fintech projects that require data accuracy

## Approach
1. Call API to perform action or create data.
2. Query SQL to confirm the result in the database.
3. Assert both response and DB state.
4. Clean up via API or SQL.

## Example flow
```typescript
// 1. Create via API
const user = await userApi.createUser({ email, password });

// 2. Verify in DB
const rows = await sql.query(
  'SELECT * FROM users WHERE email = $1', [user.email]
);
expect(rows[0].status).toBe('active');

// 3. Cleanup
await userApi.deleteUser(user.id);
```

## Best practices
- Prefer API for data setup/teardown (faster, cleaner).
- Use parameterized queries to avoid SQL injection.
- Keep SQL helpers reusable.
- Cover error codes and edge cases at API level.
