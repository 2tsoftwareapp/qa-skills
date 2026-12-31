---
name: tool-stack
description: Select languages and tools for UI, API, and database automation. Use when choosing a stack, comparing Playwright vs Selenium, or planning a learning path for automation QA.
---

# Tool Stack

Choose tools based on team language preference, existing ecosystem, and long-term maintenance cost.

## Core Rules
1. Prefer one primary language and become strong in it.
2. Implement API testing in code, not only in Postman/Bruno.
3. Use parameterized queries for all database checks.
4. Favor tools with strong auto-waiting and tracing when starting new projects.
5. Add mobile or performance tools only after UI, API, and SQL foundations are solid.

## Recommended options

| Layer | Preferred | Strong alternatives |
|-------|-----------|---------------------|
| Language | TypeScript / JavaScript | Java, Python, C# |
| Web UI | Playwright | Selenium, Cypress |
| API | Playwright API, REST Assured, Karate | Postman/Bruno collections + code |
| Database | Native driver or query helper in the same language | JDBC, pg, mysql2, etc. |
| Reporting | Allure, HTML reports | Custom or framework built-in |
| Version control | Git | — |

## Decision Process
When choosing or recommending a stack:
1. List the team’s current language and existing tools.
2. Evaluate maintenance cost and auto-waiting / tracing quality.
3. Prefer the option that reduces flakiness and keeps API + UI in the same language when possible.
4. If multiple options are close, choose the one the team can support long-term.

## Learning priority
1. One solid programming language (OOP, async, error handling).
2. UI automation with a maintainable page object structure.
3. API automation in code.
4. Database verification.
5. Git workflow.
6. Mobile or performance tools only after the above are solid.

## Reflection Checklist
- [ ] Is API testing implemented in code?
- [ ] Are database queries parameterized?
- [ ] Does the stack minimize hard waits and flakiness?
- [ ] Can the team maintain the chosen tools long-term?
- [ ] Are advanced tools (mobile, performance) deferred until foundations are ready?
