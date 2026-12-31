# qa-skills

Senior-level QA automation skills for AI agents.

Standard `.agents` package. Drop it into any agent that supports Agent Skills.

## Install

```bash
# Project
mkdir -p .agents/skills
cp -r .agents/skills/* /path/to/your/project/.agents/skills/

# Or global (Codex example)
mkdir -p ~/.agents/skills
cp -r .agents/skills/* ~/.agents/skills/
```

Start with the **`qa-automation`** skill.

## Skills

| Skill | What it does |
|-------|----------------|
| `qa-automation` | Main framework: principles, pyramid, workflow, structure |
| `pom-framework` | Clean Page Object Model |
| `api-sql-testing` | API + SQL verification + bundled scripts |
| `test-pyramid` | Coverage strategy and decision matrix |
| `daily-qa-tasks` | Senior daily workflow |
| `parameterized-queries` | Safe SQL patterns |
| `injection-prevention` | SQL and NoSQL injection defense |
| `tool-stack` | Language and tool selection |
| `90-day-roadmap` | 90-day learning path |

## Structure

```
.agents/skills/
├── qa-automation/
│   ├── SKILL.md
│   └── references/
├── api-sql-testing/
│   ├── SKILL.md
│   └── scripts/
└── ...
```

Each skill is self-contained. Scripts and longer references live inside the skill folder (progressive disclosure).

## Principles

- API + SQL first
- Thin UI layer
- Independent test data
- No hard sleeps
- Parameterized queries only
- Parallel-safe tests

Built from real senior automation practices.
