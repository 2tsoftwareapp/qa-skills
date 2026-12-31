# qa-skills

Senior-level QA automation skills for AI agents.

Standard `.agents` package. Drop it into any agent that supports Agent Skills.

## Structure

```
├── .agents/
│   ├── skills/          # All skills
│   └── tools/           # Shared executable tools
├── automation/         # Reference Playwright framework example
├── docs/               # Extra notes
└── README.md
```

## Install

```bash
# Project
mkdir -p .agents/skills
cp -r .agents/skills/* /path/to/your/project/.agents/skills/
cp -r .agents/tools /path/to/your/project/.agents/

# Or global (Codex example)
mkdir -p ~/.agents/skills
cp -r .agents/skills/* ~/.agents/skills/
cp -r .agents/tools ~/.agents/
```

Start with the **`qa-automation`** skill.

## Skills

| Skill | What it does |
|-------|----------------|
| `qa-automation` | Main framework: principles, pyramid, workflow, structure |
| `pom-framework` | Clean Page Object Model |
| `api-sql-testing` | API + SQL verification |
| `test-pyramid` | Coverage strategy and decision matrix |
| `daily-qa-tasks` | Senior daily workflow |
| `parameterized-queries` | Safe SQL patterns |
| `injection-prevention` | SQL and NoSQL injection defense |
| `tool-stack` | Language and tool selection |
| `90-day-roadmap` | 90-day learning path |

## Tools

Located in `.agents/tools/`:

- `sql_query.py`
- `api_create_user.py`
- `api_delete_user.py`

## Reference Example

See `automation/` for a clean Playwright project structure that follows the skills.

## Principles

- API + SQL first
- Thin UI layer
- Independent test data
- No hard sleeps
- Parameterized queries only
- Parallel-safe tests

Built from real senior automation practices.
