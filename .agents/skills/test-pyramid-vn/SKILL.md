---
name: test-pyramid-vn
description: Apply a balanced test pyramid instead of UI-heavy automation. Use when deciding what to automate, designing framework layers, or explaining strategy to the team.
---

# Test Pyramid Skill (Vietnam Context)

Shift from automating every UI screen to a balanced pyramid.

## Recommended layers
1. **Unit & Static** — owned by Dev (you support with review).
2. **API & Contract** — you own. Fast, stable, high ROI.
3. **Thin E2E (UI)** — only core happy paths and critical business flows.
4. **Exploratory** — keep manual. Find unexpected logic and UX issues.

## Decision rule
- Repeatable, stable, high-value flow → automate (prefer API first).
- New/changing UI, exploratory, third-party unstable → keep manual.
- Goal: regression from 1–2 days → 15–30 minutes.

## Architecture implication
- Strong API helpers + SQL verification.
- Thin POM for UI.
- Independent data so tests can run in parallel.
