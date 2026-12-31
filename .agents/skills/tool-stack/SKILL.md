---
name: tool-stack
description: Select languages and tools for UI, API, and database automation. Use when choosing a stack, comparing Playwright vs Selenium, or planning a learning path for automation QA.
---

# Tool Stack

Choose tools based on team language preference, existing ecosystem, and maintenance cost.

## Recommended options

| Layer | Preferred | Strong alternatives |
|-------|-----------|---------------------|
| Language | TypeScript / JavaScript | Java, Python, C# |
| Web UI | Playwright | Selenium, Cypress |
| API | Playwright API, REST Assured, Karate | Postman/Bruno collections + code |
| Database | Native driver or query helper in the same language | JDBC, pg, mysql2, etc. |
| Reporting | Allure, HTML reports | Custom or framework built-in |
| Version control | Git | — |

## Selection guidance
- **Playwright** — fastest growing, excellent auto-waiting, built-in tracing, works well for both UI and API.
- **Selenium + TestNG/JUnit** — mature, common in large enterprise Java environments.
- **API testing** — almost always required for mid/senior roles; implement it in code, not only in Postman.
- **SQL** — use parameterized queries from the test code to verify data.
- Prefer one primary language and become strong in it (OOP, async, error handling).

## Learning priority
1. One solid programming language.
2. UI automation with a maintainable page object structure.
3. API automation in code.
4. Database verification.
5. Git workflow.
6. Mobile or performance tools only after the above are solid.
