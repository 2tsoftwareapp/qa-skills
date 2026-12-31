---
name: daily-qa-tasks
description: Upgrade the six everyday QA tasks from Manual to Senior Automation level. Use when reviewing daily work, mentoring, deciding what to automate, or planning a senior-level workflow.
---

# Daily QA Tasks

Move from manual execution to senior-level ownership of the six core daily activities.

## Core Rules
1. Assess risk and ROI before writing any automation.
2. Verify backend logic and data (API + SQL) before or alongside UI.
3. Never use hard sleeps; prefer framework waits.
4. Create independent test data via API helpers.
5. Keep exploratory and unstable flows manual.

## The six tasks

| Task | Manual approach | Senior Automation approach |
|------|-----------------|----------------------------|
| Read specification & select cases | Document every screen in detail | Assess risk and ROI; automate only high-frequency, stable flows |
| Test API & database | Occasional manual API calls | Verify backend logic and data first; use multi-table queries for confirmation |
| Prepare test data | Fill forms by hand each time | API helpers that create and clean up independent data |
| Write & maintain scripts | None | Clean page objects, stable locators, no hard sleeps |
| Debug & report issues | Screenshots and videos | Trace viewer, API payloads, and database state to isolate FE/BE/script problems |
| Regression & reporting | 1–2 days of manual clicking | Parallel automated run (target 15–30 min) plus clear risk summary |

## Daily Process (structured)
1. **Spec & Risk** — List candidate flows and score them (frequency, stability, business impact).
2. **API & SQL** — Design or execute backend verification first.
3. **Script & POM** — Implement or update only the selected thin UI flows.
4. **Report & Review** — Run, measure time, and summarize residual risk.

## Reflection Checklist (end of day or sprint)
- [ ] Were high-ROI flows prioritized?
- [ ] Was API + SQL used before UI where possible?
- [ ] Is all test data independent?
- [ ] Are there any hard sleeps or shared state?
- [ ] Can regression finish in under 30 minutes?
- [ ] Is exploratory work still protected?

## Ownership boundary
- **Core QA ownership**: business analysis, API and database verification, maintainable page objects, locator and wait strategy, regression execution, and reporting.
- **Coordination only**: read pipeline logs and attach an existing test command to a pipeline that DevOps already maintains.
