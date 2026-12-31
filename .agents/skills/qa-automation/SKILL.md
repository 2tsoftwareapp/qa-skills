---
name: qa-automation
description: Complete senior-level QA automation framework. Use when building or improving test automation, designing page objects, writing API+SQL tests, deciding test pyramid coverage, organizing project structure, or mentoring automation practices on any project.
---

# QA Automation Framework

Senior-level QA automation practices: balanced test pyramid, clean Page Object Model, API+SQL verification, independent data, and fast regression.

## Core Principles

1. **API + SQL first** — Verify business logic at API and database layers whenever possible.
2. **Thin UI layer** — Automate only critical user journeys (happy paths + high-risk flows).
3. **Page Object Model** — Locators and actions live only in page classes.
4. **Independent test data** — Create via API helpers, clean up after every test.
5. **No hard sleeps** — Rely on auto-waiting or explicit waits.
6. **Parameterized queries only** — Never concatenate SQL strings.
7. **Parallel-safe** — Tests must run concurrently without shared state.

## Test Pyramid Targets

| Layer          | Share    | Owner     | Speed     | Stability |
|----------------|----------|-----------|-----------|-----------|
| Unit & Static  | 50–70%  | Devs      | Very fast | Very high |
| API & Contract | 20–30%  | QA        | Fast      | High      |
| Thin E2E (UI)  | 10–15%  | QA        | Medium    | Medium    |
| Exploratory    | Continuous | QA      | Slow      | N/A       |

Prefer API+SQL over UI for the same logic. Keep UI suite small and stable.

## Recommended Project Structure

```
<project>/
├── tests/
│   ├── e2e/              # Thin UI tests only
│   └── api/              # API-level tests
├── pages/                # Page Object Model classes
├── api/                  # API helpers (create/cleanup data)
├── utils/
│   └── sql-helper.ts    # Parameterized SQL
├── data/                 # Optional static fixtures
├── playwright.config.ts
└── .env
```

## Bundled Tools

Executable scripts live inside skills (standard `.agents` layout):

- `api-sql-testing/scripts/sql_query.py`
- `api-sql-testing/scripts/api_create_user.py`
- `api-sql-testing/scripts/api_delete_user.py`

See the `api-sql-testing` skill for usage.

## Daily Workflow

1. **Spec & Risk** — Identify high-frequency, stable, high-impact flows. Skip unstable or low-ROI ones.
2. **API & SQL** — Design or execute backend verification first.
3. **Script & POM** — Implement only selected thin UI flows with clean page objects.
4. **Report & Review** — Run in parallel, measure time, summarize residual risk.

Target full regression under 30 minutes.

## Ownership Boundary

- **QA owns**: risk analysis, API+SQL verification, page objects, locators, waits, regression execution, reporting.
- **QA does not own**: CI/CD infrastructure. Only attach an existing test command to a pipeline maintained by DevOps.

## Decision Matrix (Automate vs Manual)

| Question                          | Prefer Automate (API) | Keep Manual      |
|-----------------------------------|-----------------------|------------------|
| Repeated every release?           | Yes                   | No               |
| UI stable for weeks?              | Yes                   | No               |
| Same logic via API + DB?          | Yes                   | UI only if required |
| High business impact?             | Yes                   | Lower priority   |
| Independent data possible?        | Yes                   | Fix data first   |

## Reflection Checklist

Before finishing any automation work:

- [ ] Coverage is API-heavy and UI-thin
- [ ] Locators exist only inside page objects
- [ ] No hard sleeps anywhere
- [ ] Test data is created independently and cleaned up
- [ ] All SQL uses parameterized queries
- [ ] Tests can run in parallel without shared state
- [ ] Exploratory testing remains manual and valued
- [ ] Regression target is under 30 minutes

## Related Skills

Load these for deeper guidance:

- `pom-framework` — Page Object Model rules and examples
- `api-sql-testing` — API + database verification patterns + bundled scripts
- `test-pyramid` — Detailed pyramid and anti-patterns
- `daily-qa-tasks` — Upgrading the six everyday tasks
- `parameterized-queries` — Safe SQL patterns
- `injection-prevention` — SQL and NoSQL injection defense
- `tool-stack` — Language and tool selection
- `90-day-roadmap` — Practical learning path

## Anti-patterns

- Automating every UI screen
- Locators or waits inside test files
- Hard-coded or shared test data
- String-concatenated SQL
- Skipping API tests because UI tests exist
- Treating exploratory work as low value
