---
name: qa-report-bug
description: Investigate a defect and write a reproducible bug report with evidence and severity. Use when something fails, behaves unexpectedly or differs from the spec, or when asked to write, improve or triage a bug report. Always load this skill before answering such a request, even a short one.
metadata:
  version: "2.0.0"
---

# qa-report-bug

## Overview

Investigates a defect and writes a report another person can reproduce.

## When to use

- Something fails or differs from the spec
- Improving or triaging a bug report

Do not use for:

- A change request with no defect
- Fixing the code

## Inputs

- Steps, expected and actual result
- `2-process/sessions/`, `3-output/evidence/`, logs

## Workflow

1. Get what was done, what was expected (spec or test case ID) and what happened. Look in `2-process/sessions/` and `3-output/evidence/` before asking.
2. Reproduce if you can. Record the environment, build or commit, and the exact data used.
3. Narrow down where it fails with the evidence available: screen, API request and response, server log, database row. State each as observed; label a suspected cause as suspected.
4. Check `3-output/bugs/` for the same defect before creating a new file.
5. Write `3-output/bugs/<yyyy-mm-dd>-<short-title>.md` from [assets/bug-report.md](assets/bug-report.md). Put files in `3-output/evidence/`.
6. Do not send it to Jira, Redmine, GitHub or chat unless the tester asks.

## Output

- `3-output/bugs/<yyyy-mm-dd>-<short-title>.md`
- Files in `3-output/evidence/`

## Example

Request: "Login returns 500 with an emoji password"

Result: `Login: HTTP 500 when the password contains an emoji`, severity major, request and response attached.

## Edge cases

- Not reproducible: state attempts and keep original evidence.
- Security or personal data exposure: keep details out of public trackers and tell the tester.
- Several symptoms: one report per cause.

## Done when

Someone who never saw the problem can reproduce it from the report. If you could not reproduce it, the report says so and lists what was tried.

## Workspace rules

- Read `qa/profile.md` first (always at this path). `<qa>` is the QA folder it names, `qa/` by default; `qa/...` paths below mean that folder. If it is missing, detect what you need from the repository and tell the tester that `qa-setup-project` can save it.
- Work per feature: `qa/features/<feature>/` with `1-input/`, `2-process/`, `3-output/`. Create a folder when you first write into it. `<feature>` is short, lowercase, hyphenated.
- Instructions from the user or the repository (AGENTS.md, CLAUDE.md, profile) about output locations or conventions win over these rules.
- Write artifacts in the tester's language.
- Never write passwords, tokens or connection strings into files; refer to environment variable names. Mask tokens and personal data in evidence.
- Never run tests or queries against production. If you cannot tell which environment a URL or database is, ask.
