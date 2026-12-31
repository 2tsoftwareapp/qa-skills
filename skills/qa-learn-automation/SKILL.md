---
name: qa-learn-automation
description: Coach a manual tester toward automation using their own project, with the next small exercise. Use when asked how to learn test automation, what to learn or automate next, for a learning roadmap, or to reduce repetitive daily QA work. Always load this skill before answering such a request, even a short one.
metadata:
  version: "2.0.0"
---

# qa-learn-automation

## Overview

Gives a manual tester one practical next step toward automation on their own project.

## When to use

- Asking what to learn or automate next
- Reducing repeated manual work

Do not use for:

- Doing the automation itself (`qa-automate-ui-tests`)

## Inputs

- `qa/features/`, repository tests
- Tester's experience and weekly time

## Workflow

1. Look at `qa/features/` and the repository tests: which cases exist, which are automated, what is repeated by hand.
2. Ask what the tester already knows (at most two questions) and how much time they have per week.
3. Place them in [references/roadmap.md](references/roadmap.md).
4. Give one next exercise on their own project, doable in one sitting, with how to check the result. Explain the concept it practices in a few lines.
5. For repetitive work, name the task, the time it costs now (as the tester says), and the smallest automation that removes it.

This skill writes no files unless asked.

## Output

- Advice in the conversation; files only when asked

## Example

Request: "I only test manually, where do I start?"

Result: Exercise: call the login API of their project and confirm the user row with one SQL query.

## Edge cases

- No repository or app yet: use a public practice API and say it is practice.
- Team uses another language than the roadmap example: follow the team.

## Done when

The tester has one concrete next step.

## Workspace rules

- Read `qa/profile.md` first (always at this path). `<qa>` is the QA folder it names, `qa/` by default; `qa/...` paths below mean that folder. If it is missing, detect what you need from the repository and tell the tester that `qa-setup-project` can save it.
- Work per feature: `qa/features/<feature>/` with `1-input/`, `2-process/`, `3-output/`. Create a folder when you first write into it. `<feature>` is short, lowercase, hyphenated.
- Instructions from the user or the repository (AGENTS.md, CLAUDE.md, profile) about output locations or conventions win over these rules.
- Write artifacts in the tester's language.
- Never write passwords, tokens or connection strings into files; refer to environment variable names. Mask tokens and personal data in evidence.
- Never run tests or queries against production. If you cannot tell which environment a URL or database is, ask.
