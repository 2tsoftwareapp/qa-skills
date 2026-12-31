# Agent Tools

These are tool definitions designed for AI agents (ReAct-style or function-calling).

## Available Tools

| Tool | Purpose |
|------|---------|
| `sql_query` | Run parameterized SQL and return rows |
| `api_create_user` | Create test user via API |
| `api_delete_user` | Delete user via API (cleanup) |

## Usage by Agent

Agents should:
1. Read the tool schema (name, description, parameters).
2. Emit a proper Action + Action Input.
3. Receive the Observation from the actual implementation.

Actual execution logic lives in:
- `utils/sql-helper.ts`
- `api/user-api.ts`

## Adding New Tools

1. Create a new file in `tools/` exporting a schema object.
2. Add it to `tools/index.ts`.
3. Implement the real logic in `api/` or `utils/` if needed.
