---
name: test-pyramid
description: Design and apply a balanced test pyramid. Use when deciding automation scope, prioritizing API over UI, setting coverage targets, or explaining testing strategy to the team.
---

# Test Pyramid

Use a balanced pyramid so most verification is fast and stable, while keeping a thin layer of end-to-end tests and exploratory work.

## Target distribution

| Layer | Share | Owner | Speed | Stability | Primary value |
|-------|-------|-------|-------|-----------|---------------|
| Unit & Static | 50–70% | Developers | Very fast | Very high | Catch logic errors early |
| API & Contract | 20–30% | QA | Fast | High | Verify business rules and integrations |
| Thin E2E (UI) | 10–15% | QA | Medium | Medium | Cover critical user journeys only |
| Exploratory | Continuous | QA | Slow | N/A | Discover unexpected issues |

## Layer guidance

### Unit & Static
- Owned by developers.
- QA reviews coverage on critical modules and suggests missing cases.

### API & Contract (highest ROI for QA)
- Test endpoints independently of the UI.
- Assert status codes, schemas, business rules, and error responses.
- Pair with database queries to confirm actual state.
- Prefer this layer whenever the same logic can be verified without the UI.

### Thin E2E
- Automate only core happy paths and high-risk journeys.
- Example: Login → Search → Add to cart → Checkout → Confirmation.
- Keep the suite small and stable.

### Exploratory
- Keep manual for new or frequently changing UI, UX issues, and complex edge cases.

## Decision matrix

| Question | Automate (prefer API) | Keep manual |
|----------|-----------------------|-------------|
| Repeated every release? | Yes | No |
| UI stable for the next few weeks? | Yes | No |
| Same logic available via API + DB? | Yes | UI only if required |
| High business or compliance impact? | Yes | Lower priority |
| Independent data possible? | Yes | Fix data first |

## Goals
- Reduce full regression from days to under 30 minutes.
- Majority of automated checks live at the API layer.
- UI automation stays thin and reliable.
- Exploratory testing remains a valued activity.

## Architecture implications
- Strong reusable API helpers.
- Database verification helpers.
- Thin, stable page objects for the few E2E flows.
- Independent test data for parallel execution.

## Anti-patterns
- Automating every UI screen.
- Skipping API tests because UI tests exist.
- Shared or hard-coded data that blocks parallel runs.
- Treating exploratory work as low value.
