---
name: qa-run-and-report-tests
description: Run tests, classify failures and write the test execution report or daily QA report. Use when asked to run tests or regression, find why a test run failed or is flaky, summarize results, or write today's QA or standup report. Always load this skill before answering such a request, even a short one.
metadata:
  version: "2.0.0"
---

# qa-run-and-report-tests

## Overview

Runs tests or collects results, classifies failures and reports the state honestly.

## When to use

- Running tests or regression
- Investigating a failed or flaky run
- Writing a test or daily report

Do not use for:

- Writing new tests (`qa-automate-ui-tests`, `qa-test-api-database`)
- Writing a defect report (`qa-report-bug`)

## Inputs

- Test commands from `qa/profile.md`
- Run output, `testcases.md`, bug files, manual results from the tester

## Workflow

1. Run tests only if asked to; a report request alone uses existing results, `testcases.md` status and today's bug files.
2. Run commands from the profile. Start with the affected tests, then the full suite if asked.
3. Classify each failure: app defect, test script, test data, environment, or unknown. Rerun once to detect flakiness; a pass on rerun is reported as flaky, not as pass.
4. Do not weaken or skip a test to make it pass. Propose the fix.
5. Include manual results the tester gives you. Never fill in results for cases nobody ran.
6. Write `3-output/reports/<yyyy-mm-dd>-<run>.md` from [assets/report.md](assets/report.md). A report covering several features goes to `qa/shared/reports/`.

## Output

- `3-output/reports/<yyyy-mm-dd>-<run>.md` or `qa/shared/reports/`

## Example

Request: "Write today's QA report"

Result: 12 passed, 1 failed (app defect, bug linked), 3 not run.

## Edge cases

- Suite cannot start: report it as an environment failure with the first error.
- No results available: say so instead of writing numbers.
- Very long suite: confirm before starting it.

## Done when

The report states what was run, what was not, and the remaining risk. Offer `qa-report-bug` for app defects.

## Workspace rules

- Read `qa/profile.md` first (always at this path). `<qa>` is the QA folder it names, `qa/` by default; `qa/...` paths below mean that folder. If it is missing, detect what you need from the repository and tell the tester that `qa-setup-project` can save it.
- Work per feature: `qa/features/<feature>/` with `1-input/`, `2-process/`, `3-output/`. Create a folder when you first write into it. `<feature>` is short, lowercase, hyphenated.
- Instructions from the user or the repository (AGENTS.md, CLAUDE.md, profile) about output locations or conventions win over these rules.
- Write artifacts in the tester's language.
- Never write passwords, tokens or connection strings into files; refer to environment variable names. Mask tokens and personal data in evidence.
- Never run tests or queries against production. If you cannot tell which environment a URL or database is, ask.
