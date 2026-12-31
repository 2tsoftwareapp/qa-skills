---
name: test-pyramid
description: Design and apply a balanced test pyramid. Use when deciding automation scope, prioritizing API over UI, setting coverage targets, or explaining testing strategy to the team.
---

# Test Pyramid

Use a balanced pyramid so most verification is fast and stable, while keeping a thin layer of end-to-end tests and exploratory work.

## Core Rules (always apply)
1. Prefer API + database verification over UI whenever the same logic can be checked without the UI.
2. Keep UI automation thin — only critical user journeys.
3. Exploratory testing stays manual and valued.
4. Target full regression under 30 minutes.

## Target distribution

| Layer | Share | Owner | Speed | Stability | Primary value |
|-------|-------|-------|-------|-----------|---------------|
| Unit & Static | 50–70% | Developers | Very fast | Very high | Catch logic errors early |
| API & Contract | 20–30% | QA | Fast | High | Verify business rules and integrations |
| Thin E2E (UI) | 10–15% | QA | Medium | Medium | Cover critical user journeys only |
| Exploratory | Continuous | QA | Slow | N/A | Discover unexpected issues |

## Decision Process (Self-Consistency style)
When deciding whether to automate a flow:
1. Generate at least three independent assessments using the decision matrix below.
2. Compare the conclusions.
3. Choose the option that appears most consistently, preferring API when there is disagreement.

### Decision matrix

| Question | Automate (prefer API) | Keep manual |
|----------|-----------------------|-------------|
| Repeated every release? | Yes | No |
| UI stable for the next few weeks? | Yes | No |
| Same logic available via API + DB? | Yes | UI only if required |
| High business or compliance impact? | Yes | Lower priority |
| Independent data possible? | Yes | Fix data first |

## Reflection Checklist (run before finalizing a recommendation)
- [ ] Is there an API path that covers the same logic?
- [ ] Is the proposed UI suite still thin?
- [ ] Can the tests run in parallel with independent data?
- [ ] Have exploratory cases been explicitly kept manual?
- [ ] Does the plan reduce regression time significantly?

## Anti-patterns
- Automating every UI screen.
- Skipping API tests because UI tests exist.
- Shared or hard-coded data that blocks parallel runs.
- Treating exploratory work as low value.
