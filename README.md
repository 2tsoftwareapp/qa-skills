# qa-skills

**QA Automation Framework for AI Agents**

Install this into your agent to get senior-level QA automation capabilities: skills, tools, architecture guidance, and best practices.

## What You Get

- **Skills** — Ready-to-use agent skills for POM, API+SQL, test pyramid, daily workflow, etc.
- **Tools** — Executable Python tools (`sql_query`, `api_create_user`, ...)
- **Framework Guidance** — How to structure folders, tests, data, and page objects on any project
- **Standards** — Clean code rules, reflection checklists, anti-patterns

## Installation

### For Agents Supporting Agent Skills

Point your agent to this repository or copy the `.agents/skills/` folder into your agent's skills directory.

The main entry skill is:

```
.agents/skills/qa-framework/SKILL.md
```

### Tools

```bash
cd tools
pip install -r requirements.txt
```

Agents can invoke tools via shell (see `tools/README.md`).

## How an Agent Should Use This

1. Load the `qa-framework` skill when starting automation work.
2. Follow the recommended project structure.
3. Use related skills (`pom-framework`, `api-sql-testing`, `test-pyramid`, etc.) as needed.
4. Call tools in `tools/` for SQL and API operations.
5. Apply reflection checklists before finishing.

## Repository Structure

```
qa-skills/
├── .agents/skills/          # All agent skills
│   └── qa-framework/         # Main entry skill
├── automation/              # Reference Playwright implementation
├── tools/                   # Executable tools for agents
└── README.md
```

## Core Skills

| Skill | Purpose |
|-------|---------|
| `qa-framework` | Main framework skill (start here) |
| `pom-framework` | Page Object Model |
| `api-sql-testing` | API + SQL |
| `test-pyramid` | Coverage strategy |
| `daily-qa-tasks` | Senior workflow |
| `injection-prevention` | Security |
| `parameterized-queries` | Safe SQL |
| `react` | Tool-using agent pattern |

## Philosophy

- API + SQL first
- Thin UI layer
- Independent test data
- No hard sleeps
- Clean, maintainable structure

This is designed so an agent can drop into any project and immediately apply consistent, senior-level automation practices.
