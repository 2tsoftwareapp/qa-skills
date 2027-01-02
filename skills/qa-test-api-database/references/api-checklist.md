<!-- qa-skills api-checklist 2.10.0 -->
# API checks per endpoint

| Area | Check | Expected |
|---|---|---|
| Success | valid request | documented status, body shape and types, data stored once |
| Required fields | each one missing, null, empty | 400 or 422 naming the field, nothing stored |
| Types and limits | wrong type, min-1, max+1 | rejected, no 500 |
| Authentication | no token, expired token | 401 |
| Authorization | user A reads or changes user B's object by ID | 403 or 404, unchanged |
| Not found | unknown ID | 404 |
| Duplicates | same request twice, or in parallel | one record or a clear 409 |
| Extra fields | send `role`, `id`, `isAdmin` | ignored or rejected, never applied |
| Lists | paging limits, sort, filter with no result | stable order, correct total |
| Errors | any failure | no stack trace, SQL or secret in the body |

Run authorization checks only with test accounts on a test environment.
