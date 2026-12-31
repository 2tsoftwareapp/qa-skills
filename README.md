# qa-skills

QA Skills Framework: From **Manual Tester → Senior Automation** (Vietnam market 2026).

Focus on practical skills that raise salary: API + SQL + clean POM + fast regression.

## Agent Skills (`.agents/skills/`)

| Skill | Purpose |
|-------|---------|
| `pom-framework` | Clean Page Object Model architecture & templates |
| `api-sql-testing` | API + SQL verification and independent data |
| `daily-qa-tasks` | Upgrade the 6 everyday tasks to Senior level |
| `tool-stack-vn` | Tool & language choice for Product vs Banking |
| `test-pyramid-vn` | Balanced pyramid instead of UI-heavy automation |
| `90-day-roadmap` | Practical 90-day learning & execution plan |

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
- **61–90**: Parallel < 30 min, measure ROI, polish for CV

See `docs/` and `.agents/skills/` for full details.
