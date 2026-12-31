# Agent Tools

Executable tools for AI agents (Python).

## Setup
```bash
cd tools
pip install -r requirements.txt
```

## Available Tools

| Tool | Command | Purpose |
|------|---------|---------|
| `sql_query` | `python sql_query.py '<sql>' '<json_params>'` | Run parameterized SQL |
| `api_create_user` | `python api_create_user.py '<json>'` | Create user via API |
| `api_delete_user` | `python api_delete_user.py '<json>'` | Delete user via API |

## Examples

```bash
# SQL
python sql_query.py "SELECT id, email FROM users WHERE email = %s" '["test@example.com"]'

# Create user
python api_create_user.py '{"email":"test@example.com","password":"Pass123!"}'

# Delete user
python api_delete_user.py '{"id":"u_123"}'
```

All tools print JSON to stdout so agents can parse the Observation easily.

## Environment
Tools read from environment variables (see `.env.example` in repo root):
- `DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER`, `DB_PASSWORD`
- `API_BASE_URL`
