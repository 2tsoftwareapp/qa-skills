# qa-skills

QA Skills Framework: From Manual Tester to Senior Automation.

Practical skills + automation framework + agent tools.

## Repository Structure

```
qa-skills/
├── .agents/skills/     # Agent Skills (prompt + guidance)
├── automation/         # Playwright framework (TypeScript)
│   ├── pages/
│   ├── api/
│   ├── utils/
│   ├── tests/
│   └── playwright.config.ts
├── tools/              # Executable agent tools (Python)
│   ├── *.py
│   └── requirements.txt
└── README.md
```

## Agent Skills

See `.agents/skills/` for detailed, agent-ready instructions.

| Skill | Purpose |
|-------|---------|
| `pom-framework` | Page Object Model |
| `api-sql-testing` | API + SQL verification |
| `injection-prevention` | SQL / NoSQL injection prevention |
| `parameterized-queries` | Safe query patterns |
| `daily-qa-tasks` | Senior-level daily workflow |
| `tool-stack` | Tool selection |
| `test-pyramid` | Balanced test pyramid |
| `90-day-roadmap` | 90-day plan |
| `prompt-engineering` | Advanced prompting |
| `chain-of-thought` | Chain of Thought |
| `self-consistency` | Self-Consistency |
| `react` | ReAct framework |

## Automation Framework

```bash
cd automation
npm install
cp .env.example .env
npx playwright test
```

## Agent Tools

```bash
cd tools
pip install -r requirements.txt

python sql_query.py "SELECT 1"
python api_create_user.py '{"email":"a@b.com","password":"x"}'
```

## 90-Day Path

- **1–30**: API + SQL + Git
- **31–60**: Automate core flows with POM
- **61–90**: Parallel regression < 30 min
