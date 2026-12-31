# qa-skills

**QA Automation Plugin for AI Agents**  
Standard `.agents` skills package based on senior-level automation practices.

## Installation

Copy the skills into your agent's skills directory:

```bash
# Project-level (recommended)
mkdir -p .agents/skills
cp -r qa-skills/.agents/skills/* .agents/skills/

# Or personal/global (example for Codex)
mkdir -p ~/.agents/skills
cp -r qa-skills/.agents/skills/* ~/.agents/skills/
```

Main entry skill: **`qa-automation`**

## What You Get

A complete set of skills that teach an agent how to:

- Design a balanced test pyramid (API-heavy, thin UI)
- Build clean Page Object Model frameworks
- Write API + SQL verification with independent data
- Organize project folders, tests, and data
- Follow senior daily workflow and ownership boundaries
- Avoid common anti-patterns (hard sleeps, shared data, UI bloat)

## Skills Included

| Skill                  | Purpose                                      |
|------------------------|----------------------------------------------|
| `qa-automation`        | Main framework (start here)                  |
| `pom-framework`        | Page Object Model rules + examples           |
| `api-sql-testing`      | API + SQL verification patterns              |
| `test-pyramid`         | Coverage targets and decision matrix         |
| `daily-qa-tasks`       | Upgrade six everyday tasks to senior level   |
| `parameterized-queries`| Safe SQL query patterns                      |
| `injection-prevention` | SQL & NoSQL injection defense                |
| `tool-stack`           | Language and tool selection                  |
| `90-day-roadmap`       | 90-day learning path                         |

## Usage

1. Install the skills as shown above.
2. In any project, ask the agent to apply QA automation practices.
3. The agent loads `qa-automation` (or a more specific skill) and follows the principles, structure, and checklists.

## Structure

```
.agents/skills/
├── qa-automation/          # Main skill
├── pom-framework/
├── api-sql-testing/
├── test-pyramid/
└── ...
```

Each skill follows the open Agent Skills specification (`SKILL.md` with required frontmatter).

## Philosophy

- API + SQL first
- Thin, stable UI layer
- Independent test data
- No hard sleeps
- Parameterized queries only
- Parallel-safe tests
- Exploratory testing stays valued

Built from real senior automation practices. Drop it into any agent that supports `.agents/skills`.
