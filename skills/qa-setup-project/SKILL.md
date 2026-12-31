---
name: qa-setup-project
description: Set up the QA workspace in a repository. Scans the project (stack, test framework, API, database), writes qa/profile.md and creates the qa/ input, process and output folders. Use when starting QA work in a new project, or when asked to set up, initialize or organize the QA folders. Always load this skill before answering such a request, even a short one.
metadata:
  version: "2.0.0"
---

# qa-setup-project

## Overview

Prepares a repository for QA work by recording how the project is built and tested, and creating the workspace.

## When to use

- First QA task in a repository
- Stack, test command or test environment changed

Do not use for:

- Writing test cases (`qa-write-test-cases`)
- Running tests (`qa-run-and-report-tests`)

## Inputs

- Repository files (manifests, config, example env files)
- Test environment URL and first feature name, from the tester

## Workflow

1. Detect from the repository, reading only manifests and config: language, test framework, where tests live and how they are named, how to run them, API definition (OpenAPI, routes), database type, environment variable names (from example env files, never from real `.env` values).
2. No source code (black-box testing) is fine: record the app URL only.
3. Ask only what you could not detect and need: test environment URL, and the first feature to work on. At most two questions; leave unknown fields as `unknown`.
4. Write `qa/profile.md` from [assets/profile.md](assets/profile.md). If it exists, update changed fields and keep the tester's edits.
5. Create `qa/features/<feature>/1-input/` for the first feature and tell the tester to put the spec, ticket or screenshots there.
6. Append the lines of [assets/gitignore.txt](assets/gitignore.txt) to the repository `.gitignore`, skipping lines already present. If the QA folder is not `qa/`, replace the leading `qa/` in those lines with its name. Confirm with `git check-ignore -q <qa>/features/x/3-output/a`.
7. If the project has a database and `uv` is not installed, say so: `qa-test-api-database` needs it unless a database client is already available.

## Output

- `qa/profile.md`
- `qa/features/<feature>/1-input/`
- Ignore lines in `.gitignore`

## Example

Request: "Set up QA for this project"

Result: Detected pytest and SQLite, asked for the test URL and first feature, wrote `qa/profile.md` and `qa/features/login/1-input/`.

## Edge cases

- Monorepo with several apps: ask which app, or record one section per app.
- No git repository: create the folders, skip the ignore check and say so.
- `qa/` already used for something else: ask for another folder name and record it in the profile.

## Done when

`qa/profile.md` exists, the input folder exists, and you told the tester what was detected, what is unknown and the next step (`qa-write-test-cases`).

## Workspace rules

- Read `qa/profile.md` first (always at this path). `<qa>` is the QA folder it names, `qa/` by default; `qa/...` paths below mean that folder. If it is missing, detect what you need from the repository and tell the tester that `qa-setup-project` can save it.
- Work per feature: `qa/features/<feature>/` with `1-input/`, `2-process/`, `3-output/`. Create a folder when you first write into it. `<feature>` is short, lowercase, hyphenated.
- Instructions from the user or the repository (AGENTS.md, CLAUDE.md, profile) about output locations or conventions win over these rules.
- Write artifacts in the tester's language.
- Never write passwords, tokens or connection strings into files; refer to environment variable names. Mask tokens and personal data in evidence.
- Never run tests or queries against production. If you cannot tell which environment a URL or database is, ask.
