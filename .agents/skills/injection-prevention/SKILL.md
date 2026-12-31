---
name: injection-prevention
description: Prevent SQL and NoSQL injection in application code and test automation. Use when writing database queries, reviewing SQL/NoSQL helpers, creating test data access, or auditing for injection risks.
---

# Injection Prevention

Eliminate SQL and NoSQL injection risks through parameterization, type enforcement, and least privilege.

## Core Rules
1. Always use parameterized queries / prepared statements for SQL.
2. Explicitly cast or sanitize all values before inserting them into NoSQL query objects.
3. Never concatenate or interpolate untrusted input into query strings or query documents.
4. Apply least-privilege database accounts for both application and test code.
5. Prefer allow-lists for dynamic field or collection names.

## SQL Injection Prevention

### Dangerous pattern
```javascript
// Never do this
const query = `SELECT * FROM users WHERE email = '${email}'`;
```

### Safe pattern (parameterized)
```typescript
// Node.js (pg)
await client.query(
  'SELECT * FROM users WHERE email = $1 AND status = $2',
  [email, status]
);
```

```java
// Java JDBC
PreparedStatement stmt = conn.prepareStatement(
  "SELECT * FROM users WHERE email = ? AND status = ?"
);
stmt.setString(1, email);
stmt.setString(2, status);
```

### Additional SQL defenses
- Use ORMs or query builders that parameterize by default.
- Avoid dynamic table/column names; if required, use a strict allow-list.
- Grant the database user only the minimum required permissions.

## NoSQL Injection Prevention (MongoDB-focused)

### Dangerous pattern
```javascript
// User-controlled object can inject operators
db.users.find({ username: req.body.username, password: req.body.password });
```

### Safe patterns
```javascript
// 1. Explicit casting
const username = String(req.body.username);
const password = String(req.body.password);
db.users.findOne({ username, password });

// 2. Allow-list + casting
const allowed = ['username', 'email', 'status'];
const query = {};
for (const field of allowed) {
  if (req.body[field] !== undefined) {
    query[field] = String(req.body[field]);
  }
}
```

### Additional NoSQL defenses
- Disable or never use `$where` / `$function` with external input.
- Enable schema validation (Mongoose, JSON Schema, etc.).
- Strip or reject keys that start with `$` when accepting query objects from outside.

## In Test Automation
- SQL helpers must only accept parameterized queries.
- NoSQL test helpers must cast values and avoid passing raw objects from test data.
- Treat test input with the same caution as production input.

## Reflection Checklist
- [ ] All SQL uses placeholders / prepared statements
- [ ] No string concatenation of data into SQL
- [ ] NoSQL values are explicitly typed/cast
- [ ] No raw user/test objects inserted into queries
- [ ] Dynamic identifiers (if any) come from an allow-list
- [ ] Database account follows least privilege
- [ ] `$where` and similar JS execution paths are unused with external input

## Anti-patterns
- Building queries via template literals or string concatenation
- Trusting “sanitized” input without parameterization or casting
- Using a high-privilege database account for tests or the application
- Accepting arbitrary query objects from API clients or test data
