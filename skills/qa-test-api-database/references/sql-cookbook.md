<!-- qa-skills sql-cookbook 2.11.0 -->
# SQL verification queries

Replace names with the real schema. One statement per verify file.

| Goal | Query |
|---|---|
| Row created once | `SELECT COUNT(*) FROM users WHERE email = %s` |
| Stored values | `SELECT status, failed, created_at FROM users WHERE id = %s` |
| Password not stored in clear | `SELECT COUNT(*) FROM users WHERE password_hash = %s` must be 0 for the clear password |
| Child rows match parent | `SELECT o.total, SUM(i.qty * i.price) FROM orders o JOIN order_items i ON i.order_id = o.id WHERE o.id = %s GROUP BY o.total` |
| Missing related row | `SELECT o.id FROM orders o LEFT JOIN payments p ON p.order_id = o.id WHERE o.id = %s AND p.id IS NULL` |
| Duplicates | `SELECT email, COUNT(*) FROM users GROUP BY email HAVING COUNT(*) > 1` |
| Soft delete | `SELECT deleted_at FROM users WHERE id = %s` |
| Audit record | `SELECT action, actor_id FROM audit_log WHERE entity_id = %s ORDER BY created_at DESC LIMIT 5` |

SQLite uses `?` instead of `%s`. Compare money as decimals, never floats. Compare times in one time zone.
