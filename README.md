# qa-skills

QA Skills Framework: From Manual Tester to Senior Automation.

Practical skills that matter: API + SQL + clean Page Object Model + fast regression.

## Agent Skills (`.agents/skills/`)

| Skill | Purpose |
|-------|---------|
| `pom-framework` | Clean Page Object Model architecture and templates |
| `api-sql-testing` | API + SQL verification and independent data |
| `injection-prevention` | SQL and NoSQL injection prevention for code and tests |
| `parameterized-queries` | Safe parameterized query patterns across languages |
| `daily-qa-tasks` | Upgrade the six everyday tasks to senior level |
| `tool-stack` | Language and tool selection guidance |
| `test-pyramid` | Balanced pyramid instead of UI-heavy automation |
| `90-day-roadmap` | Practical 90-day learning and execution plan |
| `prompt-engineering` | Advanced prompt engineering techniques for agents |
| `chain-of-thought` | Chain of Thought reasoning for multi-step problems |
| `self-consistency` | Self-Consistency for more reliable reasoning |
| `react` | ReAct (Reason + Act) framework for tool-using agents |

## Architecture

```
pages/     → Page Object Model
api/       → API helpers (create & cleanup data)
utils/     → SQL, config, helpers
tests/     → Clean test cases
data/      → Test data
```

## Quick Start

```bash
git clone https://github.com/2tsoftwareapp/qa-skills.git
cd qa-skills
npm install
cp .env.example .env
npx playwright test
```

## 90-Day Path

- **1–30**: API + SQL + Git
- **31–60**: Automate 10–15 core flows with POM
- **61–90**: Parallel < 30 min, measure ROI, polish for portfolio

See `.agents/skills/` for detailed, agent-ready instructions.
