---
name: qa-framework
description: Complete QA automation framework for agents. Use when working on any project's test automation. Provides architecture, folder structure, tools, skills, and senior-level practices.
---

# QA Framework

Installable framework that gives an agent everything needed to do senior-level QA automation on any project.

## Core Principles

1. **API + SQL first** — Verify business logic at the API and database layers whenever possible.
2. **Thin UI** — Automate only critical user journeys with UI tests.
3. **Page Object Model** — Locators and actions live in page classes, never in tests.
4. **Independent data** — Create test data via API, clean it up afterward.
5. **No hard sleeps** — Use framework auto-waiting or explicit waits.
6. **Parameterized queries only** — Never concatenate SQL.

## Recommended Structure for Any Project

```
<project>/ 
├── tests/
│   ├── e2e/              # Thin UI tests
│   └── api/              # API-level tests
├── pages/                # Page Objects
├── api/                  # API helpers for data setup/cleanup
├── utils/
│   └── sql-helper.ts    # Parameterized SQL helper
├── data/                 # Optional static data
├── playwright.config.ts
└── .env
```

## Built-in Tools

Located in `tools/` (Python, executable):

| Tool | Usage |
|------|-------|
| `sql_query` | `python tools/sql_query.py "<sql>" '<json_params>'` |
| `api_create_user` | `python tools/api_create_user.py '<json>'` |
| `api_delete_user` | `python tools/api_delete_user.py '<json>'` |

## Standard Workflow

1. Analyze requirements and risk.
2. Decide coverage using the test pyramid (prefer API).
3. Create independent test data via API tools/helpers.
4. Implement page objects (if UI is needed) and tests.
5. Verify with API response + SQL when appropriate.
6. Clean up test data.
7. Run reflection checklist.

## Related Skills (load as needed)

- `pom-framework`
- `api-sql-testing`
- `test-pyramid`
- `daily-qa-tasks`
- `injection-prevention`
- `parameterized-queries`
- `tool-stack`

## Reflection Checklist

- [ ] Coverage is API-heavy and UI-thin
- [ ] Locators exist only in page objects
- [ ] Test data is independent and cleaned up
- [ ] All SQL is parameterized
- [ ] No hard sleeps
- [ ] Tests can run in parallel
