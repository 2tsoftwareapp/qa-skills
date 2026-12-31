---
name: daily-qa-tasks
description: Upgrade the six everyday QA tasks from Manual to Senior Automation level. Use when reviewing daily work, mentoring, deciding what to automate, or planning a senior-level workflow.
---

# Daily QA Tasks

Move from manual execution to senior-level ownership of the six core daily activities.

## The six tasks

| Task | Manual approach | Senior Automation approach |
|------|-----------------|----------------------------|
| Read specification & select cases | Document every screen in detail | Assess risk and ROI; automate only high-frequency, stable flows |
| Test API & database | Occasional manual API calls | Verify backend logic and data first; use multi-table queries for confirmation |
| Prepare test data | Fill forms by hand each time | API helpers that create and clean up independent data |
| Write & maintain scripts | None | Clean page objects, stable locators, no hard sleeps |
| Debug & report issues | Screenshots and videos | Trace viewer, API payloads, and database state to isolate FE/BE/script problems |
| Regression & reporting | 1–2 days of manual clicking | Parallel automated run (target 15–30 min) plus clear risk summary |

## Ownership boundary
- **Core QA ownership**: business analysis, API and database verification, maintainable page objects, locator and wait strategy, regression execution, and reporting.
- **Coordination only**: read pipeline logs and add an existing test command to a pipeline that DevOps already maintains. Do not build or own CI infrastructure.

## Keep manual
- Exploratory testing
- UX evaluation on rapidly changing interfaces
- Flows that depend on unstable third-party environments
