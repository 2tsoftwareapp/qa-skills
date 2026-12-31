---
name: qa-write-test-cases
description: Turn a specification, ticket or screen into an analysis and numbered test cases, and decide which cases stay manual or get automated. Use when asked to write, review or design test cases or test scenarios, analyze requirements, or assess test coverage and risk. Always load this skill before answering such a request, even a short one.
metadata:
  version: "2.0.0"
---

# qa-write-test-cases

## Overview

Produces an analysis and numbered test cases from a specification, with each case assigned to manual, API or UI.

## When to use

- Writing, reviewing or extending test cases
- Analyzing a requirement for gaps and risk

Do not use for:

- Executing tests (`qa-run-and-report-tests`)
- Reporting a defect (`qa-report-bug`)

## Inputs

- `1-input/` (spec, ticket, screenshots) or pasted text
- `qa/profile.md`

## Workflow

1. Read `qa/features/<feature>/1-input/`. If the tester pasted the spec or gave a link you can read, save it there first. No spec and no app to look at: ask for one.
2. Write `2-process/analysis.md`: what the feature does, rules and limits, open questions for the BA (each with why it matters), risks ranked high, medium, low.
3. Do not invent expected results. An unknown rule becomes a question, and its case is marked `blocked: Q<n>`.
4. Write `2-process/testcases.md` from [assets/testcases.md](assets/testcases.md). Cover, where the feature has them: main flow, validation, boundaries (min, max, one outside each), permissions, state changes, error handling, concurrency or double submit.
5. One behavior per case, concrete data, an observable expected result. IDs are `TC-<FEATURE>-001`; never renumber existing cases, retire them instead.
6. Give each case a layer using [references/automation-decision.md](references/automation-decision.md): `manual`, `api` or `ui`.

## Output

- `2-process/analysis.md`
- `2-process/testcases.md`

## Example

Request: "Write test cases for login, the password is 8 to 64 characters"

Result: Cases for 7, 8, 64 and 65 characters; a question asking whether spaces count, with its case marked `blocked: Q1`.

## Edge cases

- Spec contradicts the running app: record both and raise a question.
- Spec changed: update the affected cases, keep IDs, mark removed ones `retired`.
- Very large spec: agree on one feature at a time.

## Done when

Every rule in the spec has a case or a question. Report: number of cases by priority and layer, open questions, next step (`qa-test-api-database`, `qa-automate-ui-tests` or manual execution).

## Workspace rules

- Read `qa/profile.md` first (always at this path). `<qa>` is the QA folder it names, `qa/` by default; `qa/...` paths below mean that folder. If it is missing, detect what you need from the repository and tell the tester that `qa-setup-project` can save it.
- Work per feature: `qa/features/<feature>/` with `1-input/`, `2-process/`, `3-output/`. Create a folder when you first write into it. `<feature>` is short, lowercase, hyphenated.
- Instructions from the user or the repository (AGENTS.md, CLAUDE.md, profile) about output locations or conventions win over these rules.
- Write artifacts in the tester's language.
- Never write passwords, tokens or connection strings into files; refer to environment variable names. Mask tokens and personal data in evidence.
- Never run tests or queries against production. If you cannot tell which environment a URL or database is, ask.
