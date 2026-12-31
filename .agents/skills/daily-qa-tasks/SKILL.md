---
name: daily-qa-tasks
description: Upgrade the 6 everyday QA tasks from Manual to Senior Automation level. Use when reviewing daily work, mentoring juniors, or planning what to automate vs keep manual in Vietnamese teams.
---

# Daily QA Tasks Skill

Transform the 6 daily tasks that actually decide Senior Automation salary in Vietnam.

## The 6 Tasks

| Task | Manual | Senior Automation |
|------|--------|-------------------|
| Read Spec & choose cases | Write all test cases in Excel/Jira | Risk & ROI assessment — automate only high-repeat flows |
| Test API & SQL | Occasional Postman | Backend logic first + multi-table JOIN verification |
| Prepare test data | Manual form filling | API helpers that create & cleanup independent data |
| Write & maintain script | None | Clean POM, locator stability, no hard sleep |
| Debug & report bug | Screenshot + video | Trace Viewer + API payload + DB to pinpoint FE/BE/script |
| Regression & report | 1–2 days manual | Parallel run 15–30 min + clear risk report for PM/BA |

## QA vs DevOps Boundary (Vietnam reality)
- **85% QA owns**: business analysis, API/SQL, clean POM, locator & wait strategy, regression, reporting.
- **15% coordination only**: read pipeline logs, attach test command to existing CI. Do not build Jenkins/GitLab Runner yourself.

## Keep Manual
- Exploratory testing
- UX evaluation on frequently changing UI
- Unstable third-party flows
