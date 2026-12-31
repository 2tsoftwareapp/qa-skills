---
name: parameterized-queries
description: Use parameterized queries safely across languages and in test helpers. Use when writing SQL, creating database helpers, reviewing queries, or preventing SQL injection.
---

# Parameterized Query Patterns

Separate SQL structure from data so values can never be interpreted as code.

## Core Rules
1. Always pass values as parameters, never via string concatenation or interpolation.
2. Use the driver's placeholder style (`?`, `$1`, `:name`, `@name`).
3. Prefer helper methods that accept `(sql, params)`.
4. Handle dynamic identifiers (table/column names) with allow-lists only.

## Examples by Language

**Node.js (pg)**
```typescript
await client.query(
  'SELECT * FROM users WHERE email = $1 AND status = $2',
  [email, status]
);
```

**Node.js (mysql2)**
```typescript
await connection.execute(
  'SELECT * FROM users WHERE email = ? AND status = ?',
  [email, status]
);
```

**Java (JDBC)**
```java
PreparedStatement stmt = conn.prepareStatement(
  "SELECT * FROM users WHERE email = ? AND status = ?"
);
stmt.setString(1, email);
stmt.setString(2, status);
```

**Python**
```python
cur.execute(
  "SELECT * FROM users WHERE email = %s AND status = %s",
  (email, status)
)
```

## Test Helper Pattern
```typescript
class SqlHelper {
  async query(sql: string, params: any[] = []) {
    const result = await this.client.query(sql, params);
    return result.rows;
  }
}

// Usage
const rows = await sql.query(
  'SELECT * FROM users WHERE email = $1',
  [email]
);
```

## Common Safe Patterns
- INSERT with RETURNING
- IN / ANY clauses using array parameters
- LIKE patterns: parameterize the value, add wildcards in application code

## Reflection Checklist
- [ ] Every external value uses a placeholder
- [ ] No template literals or concatenation insert data into SQL
- [ ] Helper methods enforce the (sql, params) signature
- [ ] Dynamic identifiers are allow-listed
- [ ] NULL is passed as a real null, not the string "NULL"

## Anti-patterns
- String concatenation or template literals for values
- Building IN clauses by joining raw strings
- Trusting manual escaping instead of parameters
