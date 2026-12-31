---
name: qa-automation
description: Complete senior-level QA automation framework. Use when building or improving test automation, designing page objects, writing API+SQL tests, deciding test pyramid coverage, organizing project structure, or mentoring automation practices on any project.
---

# QA Automation Framework

Senior-level QA automation practices: balanced test pyramid, clean Page Object Model, API+SQL verification, independent data, and fast regression.

## Core Principles

1. **API + SQL first** — Verify business logic at API and database layers whenever possible.
2. **Thin UI layer** — Automate only critical user journeys.
3. **Page Object Model** — Locators and actions live only in page classes.
4. **Independent test data** — Create via API helpers, clean up after every test.
5. **No hard sleeps** — Rely on auto-waiting or explicit waits.
6. **Parameterized queries only** — Never concatenate SQL strings.
7. **Parallel-safe** — Tests must run concurrently without shared state.

## Test Pyramid Targets

| Layer          | Share    | Owner     |
|----------------|----------|-----------|
| Unit & Static  | 50–70%  | Devs      |
| API & Contract | 20–30%  | QA        |
| Thin E2E (UI)  | 10–15%  | QA        |
| Exploratory    | Continuous | QA      |

Prefer API+SQL over UI for the same logic. Keep the UI suite thin and stable.

## Daily Workflow

1. **Spec & Risk** — Identify high-frequency, stable, high-impact flows.
2. **API & SQL** — Verify backend logic and data first.
3. **Script & POM** — Implement only selected thin UI flows.
4. **Report & Review** — Run in parallel and summarize residual risk.

Target full regression under 30 minutes.

## Ownership

- **QA owns**: risk analysis, API+SQL, page objects, locators, waits, regression, reporting.
- **QA does not own**: CI/CD infrastructure.

## When you need more detail

- Project structure: see [references/project-structure.md](references/project-structure.md)
- Automation decision matrix: see [references/decision-matrix.md](references/decision-matrix.md)
- Bundled tools: see the `api-sql-testing` skill (`scripts/` folder)

## Related Skills

- `pom-framework` — Page Object Model
- `api-sql-testing` — API + SQL patterns and scripts
- `test-pyramid` — Detailed pyramid guidance
- `daily-qa-tasks` — Senior daily workflow
- `parameterized-queries` — Safe SQL
- `injection-prevention` — Injection defense
- `tool-stack` — Tool selection
- `90-day-roadmap` — Learning path

## Reflection Checklist

Before finishing:

- [ ] Coverage is API-heavy and UI-thin
- [ ] Locators only in page objects
- [ ] No hard sleeps
- [ ] Test data independent and cleaned up
- [ ] SQL is parameterized
- [ ] Tests can run in parallel
- [ ] Exploratory work remains manual

## Anti-patterns

- Automating every UI screen
- Locators or waits in test files
- Shared or hard-coded test data
- String-concatenated SQL
- Skipping API tests because UI tests exist
