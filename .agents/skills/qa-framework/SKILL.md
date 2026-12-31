---
name: qa-framework
description: Full QA automation framework for agents. Use when starting automation on a project, organizing test structure, deciding architecture, or applying senior-level QA practices. Provides skills, tools, and folder conventions.
---

# QA Framework

A complete framework for AI agents to perform senior-level QA automation work on any project.

## When to Use
- Starting test automation on a new or existing project
- Deciding folder structure, architecture, and tool usage
- Writing or reviewing tests, page objects, API helpers, or SQL verification
- Mentoring or enforcing clean automation practices

## Core Principles
1. Prefer API + SQL verification over UI when possible.
2. Keep UI automation thin (critical journeys only).
3. Use Page Object Model. Locators stay in page classes.
4. Test data must be independent (create via API, clean up after).
5. Never use hard sleeps.
6. Parameterized queries only.

## Recommended Project Structure

When working on a project, organize automation as follows:

```
project/
├── tests/
│   ├── e2e/                 # Thin UI tests
│   ├── api/                 # API tests
│   └── sql/                 # Optional direct SQL checks
├── pages/                   # Page Objects
├── api/                     # API helpers (setup/cleanup)
├── utils/
│   └── sql-helper.ts
├── data/                    # Static test data (if needed)
├── playwright.config.ts
└── .env
```

## Available Tools

Agents can use these tools (located in `tools/`):

| Tool | Purpose |
|------|---------|
| `sql_query` | Run parameterized SQL |
| `api_create_user` | Create test user |
| `api_delete_user` | Clean up user |

See `tools/README.md` for invocation.

## Workflow

1. **Analyze** — Read requirements, identify high-ROI flows.
2. **Design** — Decide API vs UI coverage (use test-pyramid skill).
3. **Setup data** — Use API helpers to create independent data.
4. **Implement** — Page objects + thin tests, or API tests.
5. **Verify** — Assert via UI response + SQL when needed.
6. **Clean up** — Always remove test data.

## Related Skills

Load these as needed:
- `pom-framework`
- `api-sql-testing`
- `test-pyramid`
- `injection-prevention`
- `parameterized-queries`
- `daily-qa-tasks`

## Reflection Checklist

Before finishing any automation task:
- [ ] Is coverage balanced (API-heavy, UI-thin)?
- [ ] Are locators only in page objects?
- [ ] Is test data independent?
- [ ] Are queries parameterized?
- [ ] No hard sleeps?
- [ ] Cleanup is handled?
