# qa-skills

**QA Automation Framework for AI Agents**

Drop this into your agent and it gains senior-level QA automation capabilities.

## Installation

1. Copy or reference this repository.
2. Agent loads skills from `.agents/skills/`.
3. Start with the main skill: `qa-framework`.

```bash
# Optional: install tool dependencies
cd tools && pip install -r requirements.txt
```

## What the Agent Gets

| Component | Location | Purpose |
|-----------|----------|---------|
| Main skill | `.agents/skills/qa-framework` | Entry point, principles, structure, workflow |
| Supporting skills | `.agents/skills/*` | POM, API+SQL, pyramid, security, etc. |
| Tools | `tools/*.py` | Executable SQL and API tools |
| Reference impl | `automation/` | Example Playwright project |

## How to Use on a Project

1. Agent loads `qa-framework` skill.
2. Follows the recommended folder structure.
3. Uses related skills when needed.
4. Calls tools in `tools/` for data setup and verification.
5. Applies reflection checklist before finishing.

## Core Principles

- API + SQL first
- Thin UI automation
- Page Object Model
- Independent test data
- No hard sleeps
- Parameterized queries only

## Skills List

- `qa-framework` (start here)
- `pom-framework`
- `api-sql-testing`
- `test-pyramid`
- `daily-qa-tasks`
- `injection-prevention`
- `parameterized-queries`
- `tool-stack`
- `prompt-engineering`
- `chain-of-thought`
- `self-consistency`
- `react`

See individual skills for details.
