---
name: qa-setup-project
description: Set up the QA workspace in a repository. Scans the project (stack, test framework, API, database), writes qa/profile.md and creates the qa/ input, process and output folders. Use when starting QA work in a new project, or when asked to set up, initialize or organize the QA folders. Always load this skill before answering such a request, even a short one.
metadata:
  version: "2.6.0"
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

1. Run the detector and read its JSON, then open only the files you need to confirm it:
   `python3 <skill-dir>/scripts/detect_project.py .`
2. Note language, test tools, how tests are run (`npm_scripts`, build files), API definitions, database type and environment variable names. Never read or print values from `.env`.
3. No source code (black-box testing) is fine: record the app URL only.
4. Ask only what detection cannot answer: test environment URL and first feature. At most two questions; unknown fields stay `unknown`.
5. Create the workspace (add `--qa-folder <name>` if the tester wants another folder than `qa`):
   `python3 <skill-dir>/scripts/init_workspace.py <feature>`
   It creates the folders, copies `assets/profile.md` to `qa/profile.md` and appends the rules of `assets/gitignore.txt`.
6. Fill `qa/profile.md` with what you detected; take run commands from the repository, else from [references/stacks.md](references/stacks.md). If it already existed, change only outdated fields.
7. Confirm the rules work: `git check-ignore -q <qa>/features/<feature>/3-output/a`.
8. Database present and `uv` missing: say that `qa-test-api-database` needs it unless a database client is available.

See [references/example.md](references/example.md).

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
- Before writing a document that has a template in `assets/`, read the template and keep its headings and columns; write `none` in an empty section.
- Write artifacts in the tester's language.
- Helper scripts and raw results you create go in `3-output/evidence/` (ignored by git), masked before saving.
- Never write passwords, tokens or connection strings into files; refer to environment variable names. Mask tokens and personal data in evidence.
- Never run tests or queries against production. If you cannot tell which environment a URL or database is, ask.
- Before the first write request (POST, PUT, PATCH, DELETE, form submit) to a URL, confirm with read-only evidence that it is the app under test; a local port may belong to another project.
