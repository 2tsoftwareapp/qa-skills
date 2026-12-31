---
name: test-pyramid-vn
description: Apply a balanced test pyramid instead of UI-heavy automation. Use when deciding what to automate, designing framework layers, calculating ROI, or explaining strategy to the team in Vietnam market.
---

# Test Pyramid Skill (Vietnam Context)

Shift from automating every UI screen to a balanced pyramid that delivers faster regression and higher salary impact.

## Recommended distribution (practical target)

| Layer | Ideal share | Owner | Speed | Stability | ROI |
|-------|-------------|-------|-------|-----------|-----|
| Unit & Static | 50–70% | Dev (QA reviews) | Very fast | Very high | High (prevents bugs early) |
| API & Contract | 20–30% | QA | Fast | High | Highest for QA |
| Thin E2E (UI) | 10–15% | QA | Medium | Medium | Medium (only critical paths) |
| Exploratory | Ongoing | QA (manual) | Slow | N/A | High for finding unknown issues |

## Layer details

### 1. Unit & Static (Dev owns)
- Unit tests for business logic, calculations, validations.
- Static analysis, lint, type check.
- QA role: review coverage of critical modules, suggest missing cases.

### 2. API & Contract (QA owns — highest priority)
- Test endpoints independently of UI.
- Validate status codes, response schema, business rules, error codes.
- Combine with SQL to verify actual database state.
- Contract tests (schema, required fields) to catch breaking changes early.
- Example: Create order via API → SQL check inventory deducted → assert response amount.

### 3. Thin E2E / UI (QA owns — keep thin)
- Only core happy paths and high-risk business flows.
- Examples: Login → Search → Add to cart → Checkout → Payment success.
- Avoid automating every screen, every validation message, every edge UI state.
- Use POM + independent data so these few tests stay stable and fast.

### 4. Exploratory (keep manual)
- New features with changing UI.
- UX, accessibility, visual issues.
- Complex business edge cases not worth coding yet.
- Third-party integrations with unstable test environments.

## Decision matrix — What to automate?

| Question | Yes → Automate | No → Keep manual |
|----------|----------------|-------------------|
| Is the flow repeated every sprint/release? | API or thin UI | Exploratory |
| Is the UI stable for the next 1–2 months? | Thin UI or API | Manual |
| Can I verify the same logic via API + SQL? | Prefer API | UI only if necessary |
| Does failure cost a lot (money, compliance)? | Yes (API + thin UI) | Lower priority |
| Can data be created independently? | Yes | Manual or fix data first |

## Practical goal for Vietnam teams
- Regression time: from 1–2 days manual → **15–30 minutes** automated.
- Majority of automated checks are API + SQL, not UI.
- UI automation covers only the critical user journeys.
- Exploratory remains a valued Senior skill (not replaced).

## Architecture implications
- Strong, reusable **API helpers** for data setup and business verification.
- **SQL helpers** for multi-table data assertion.
- Thin, stable **POM** only for the few E2E flows.
- Independent test data so API and UI tests can run in parallel.
- Clear reporting that shows API vs UI coverage separately.

## Common anti-patterns to avoid
- Automating 100% of UI screens (slow, flaky, high maintenance).
- Skipping API tests because "we have UI tests".
- Hard-coding test data that prevents parallel runs.
- Treating exploratory as low-value work.
