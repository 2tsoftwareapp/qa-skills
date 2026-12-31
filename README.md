# qa-skills

Senior-level QA automation skills for AI agents.

Plugin for Claude Code, Codex and Antigravity, built on the Agent Skills standard.

```mermaid
flowchart LR
  IN["1-input<br/>spec, ticket"] --> W["qa-write-test-cases"]
  W --> TC[("testcases.md<br/>case IDs")]
  TC --> API["qa-test-api-database"]
  TC --> UI["qa-automate-ui-tests"]
  TC --> RUN["qa-run-and-report-tests"]
  IN --> EXP["qa-explore-app"]
  API --> EV[("evidence")]
  UI --> RUN
  EXP --> EV
  EV --> BUG["qa-report-bug"]
  BUG --> OUT["3-output<br/>bugs, reports"]
  RUN --> OUT
  TC --> LEARN["qa-learn-automation"]
```

Design: [docs/architecture.md](docs/architecture.md). Changes: [CHANGELOG.md](CHANGELOG.md), current version 2.5.0.

## Install

Pick one channel per agent. Installing twice can list each skill twice.

```bash
# Claude Code (inside a session)
/plugin marketplace add 2tsoftwareapp/qa-skills
/plugin install qa-skills@qa-skills

# Codex
codex plugin marketplace add 2tsoftwareapp/qa-skills
codex plugin add qa-skills@qa-skills

# Antigravity
agy plugin install https://github.com/2tsoftwareapp/qa-skills
```

Manual fallback, from a clone of this repo (copy `tools/qa` too; the skills call it):

```bash
mkdir -p ~/.agents/skills ~/.agents/tools && cp -r skills/* ~/.agents/skills/ && cp -r tools/qa ~/.agents/tools/   # Codex, Antigravity
mkdir -p ~/.claude/skills ~/.claude/tools && cp -r skills/* ~/.claude/skills/ && cp -r tools/qa ~/.claude/tools/   # Claude Code
```

## Use

Open any project and ask your agent: "set up QA for this project" (`qa-setup-project`). Then put a spec in the feature's `1-input/` folder and ask for test cases.

| Daily task | Skill | Template | Output |
|---|---|---|---|
| Start on a project | `qa-setup-project` | profile.md | `qa/profile.md` |
| Read a spec, ask the BA | `qa-write-test-cases` | analysis.md | `2-process/analysis.md` |
| Plan a sprint or release | `qa-write-test-cases` | test-plan.md | `qa/shared/reports/` |
| Write test cases | `qa-write-test-cases` | testcases.md | `2-process/testcases.md` |
| Prepare test data | `qa-test-api-database` | test-data.md | `2-process/data/` |
| Check data with SQL | `qa-test-api-database` | setup.sql, verify.sql, cleanup.sql | `2-process/sql/` |
| Test an API | `qa-test-api-database` | api-check.json | `3-output/evidence/` |
| Automate a case | `qa-automate-ui-tests` | none | repository test folder |
| Explore | `qa-explore-app` | session.md | `2-process/sessions/` |
| Run cases by hand | `qa-run-and-report-tests` | execution-log.md | `3-output/reports/` |
| Daily report | `qa-run-and-report-tests` | report.md | `3-output/reports/` |
| Release report | `qa-run-and-report-tests` | release-report.md | `qa/shared/reports/` |
| Report a bug | `qa-report-bug` | bug-report.md | `3-output/bugs/` |
| Retest a fix | `qa-report-bug` | retest.md | `3-output/bugs/` |
| Choose what to automate | `qa-learn-automation` | automation-backlog.md | `qa/shared/` |
| Plan learning | `qa-learn-automation` | learning-plan.md | `qa/shared/` |

## Files and databases

Read: txt, md, json, csv, tsv, xlsx and xls (comments, merged and hidden cells), docx, doc (needs LibreOffice), pdf (tables, OCR). Write: xlsx (also into your own template), docx, pdf, csv, tsv, json, md. Also browser HAR files, and bugs to Redmine or Jira.

Query (read-only): PostgreSQL, MySQL, MariaDB, SQLite, SQL Server, Oracle, MongoDB.

Test case loop: import your Excel sheet → check → run → results written back by case ID → report numbers → export.

## Workspace in your project

```text
qa/
├── profile.md
├── shared/{data,sql,reports}/
└── features/<feature>/
    ├── 1-input/     # spec, ticket, screenshots
    ├── 2-process/   # analysis.md, testcases.md, data/, sql/, sessions/
    └── 3-output/    # reports/, bugs/, evidence/
```

## Develop

```bash
python3 evals/check.py
uv run --no-project --with openpyxl --with python-docx --with pdfplumber --with xlrd --with fpdf2 --with xlwt python -m unittest discover -s evals -p 'test_*.py'
python3 evals/set_version.py <x.y.z>   # new release, then update CHANGELOG.md
```

`evals/triggers.json` lists prompts and the skill each one should activate.
