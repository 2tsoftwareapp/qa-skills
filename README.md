<div align="center">

# 🧪 qa-skills

**QA agent skills for testers: from manual testing to automation**

[![tests](https://github.com/2tsoftwareapp/qa-skills/actions/workflows/tests.yml/badge.svg)](https://github.com/2tsoftwareapp/qa-skills/actions/workflows/tests.yml)
[![version](https://img.shields.io/github/v/tag/2tsoftwareapp/qa-skills?label=version&color=blue)](CHANGELOG.md)
![python](https://img.shields.io/badge/python-3.9%2B-3776AB?logo=python&logoColor=white)
![platform](https://img.shields.io/badge/platform-Linux%20%7C%20macOS%20%7C%20Windows-555)

![Claude Code](https://img.shields.io/badge/Claude%20Code-plugin-D97757)
![Codex](https://img.shields.io/badge/Codex-plugin-10A37F)
![Antigravity](https://img.shields.io/badge/Antigravity-plugin-4285F4)
![Agent Skills](https://img.shields.io/badge/standard-Agent%20Skills-8A2BE2)

[🌐 Website](https://2tsoftwareapp.github.io/qa-skills/) · [📦 Install](#-install) · [🚀 Use](#-use) · [🗂️ Files and databases](#️-files-and-databases) · [📐 Design](docs/architecture.md) · [📝 Changelog](CHANGELOG.md)

</div>

## 🔁 How it works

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
  classDef input fill:#FFE8B3,stroke:#E0A100,color:#222
  classDef skill fill:#D6E8FF,stroke:#2F6FDB,color:#222
  classDef data fill:#E9DCFF,stroke:#7B4FD6,color:#222
  classDef out fill:#D5F5DD,stroke:#2E9E52,color:#222
  class IN input
  class W,API,UI,RUN,EXP,BUG,LEARN skill
  class TC,EV data
  class OUT out
```

Design: [docs/architecture.md](docs/architecture.md). Changes: [CHANGELOG.md](CHANGELOG.md), current version 2.10.0.

## 📦 Install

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

## 🚀 Use

Open any project and ask your agent: "set up QA for this project" (`qa-setup-project`). It asks step by step, recommends answers from what it finds, and shows a preview before writing. Then put a spec in the feature's `1-input/` folder and ask for test cases.

| Daily task | Skill | Template | Output |
|---|---|---|---|
| 🏁 Start on a project | `qa-setup-project` | profile.md | `qa/profile.md` |
| 🔍 Read a spec, ask the BA | `qa-write-test-cases` | analysis.md | `2-process/analysis.md` |
| 🗓️ Plan a sprint or release | `qa-write-test-cases` | test-plan.md | `qa/shared/reports/` |
| ✍️ Write test cases | `qa-write-test-cases` | testcases.md | `2-process/testcases.md` |
| 🙈 Review test cases blind | `qa-write-test-cases` | review.md | `2-process/review.md` |
| ⏱️ Response time and load (P50, P95, P99) | `qa-test-api-database` | none | `3-output/evidence/` |
| 🧬 Prepare test data | `qa-test-api-database` | test-data.md | `2-process/data/` |
| 🗄️ Check data with SQL | `qa-test-api-database` | setup.sql, verify.sql, cleanup.sql | `2-process/sql/` |
| 🔌 Test an API | `qa-test-api-database` | api-check.json | `3-output/evidence/` |
| 🤖 Automate a case | `qa-automate-ui-tests` | none | repository test folder |
| 🧭 Explore | `qa-explore-app` | session.md | `2-process/sessions/` |
| ▶️ Run cases by hand | `qa-run-and-report-tests` | execution-log.md | `3-output/reports/` |
| 📊 Daily report | `qa-run-and-report-tests` | report.md | `3-output/reports/` |
| 🚢 Release report | `qa-run-and-report-tests` | release-report.md | `qa/shared/reports/` |
| 🔗 Requirement traceability | `qa-run-and-report-tests` | traceability.md | `3-output/reports/` |
| ✍️ UAT sign-off | `qa-run-and-report-tests` | uat-signoff.md | `qa/shared/reports/` |
| ☑️ Checklist report | `qa-run-and-report-tests` | checklist-report.md | `3-output/reports/` |
| ⏱️ Performance report | `qa-test-api-database` | performance-report.md | `3-output/reports/` |
| 🧭 Test strategy | `qa-write-test-cases` | test-strategy.md | `qa/shared/reports/` |
| 🐞 Report a bug | `qa-report-bug` | bug-report.md | `3-output/bugs/` |
| 🔂 Retest a fix | `qa-report-bug` | retest.md | `3-output/bugs/` |
| 🎯 Choose what to automate | `qa-learn-automation` | automation-backlog.md | `qa/shared/` |
| 🎓 Plan learning | `qa-learn-automation` | learning-plan.md | `qa/shared/` |

## 🗂️ Files and databases

| | Formats and engines |
|---|---|
| 📥 **Read** | txt, md, json, csv, tsv, xlsx and xls (comments, merged and hidden cells), docx, doc (needs LibreOffice), pdf (tables, OCR), browser HAR |
| 📤 **Write** | xlsx (also into your own template), docx, pdf, csv, tsv, json, md |
| 🗄️ **Query** (read-only) | PostgreSQL, MySQL, MariaDB, SQLite, SQL Server, Oracle, MongoDB |
| 🎫 **Bug trackers** | Redmine, Jira with attachments (preview first, sent only on request) |

🔄 **Test case loop:** import your Excel sheet → check → run → results written back by case ID → report numbers → export.

## 📁 Workspace in your project

```text
qa/
├── profile.md
├── templates/   # optional: your own version of a built-in template
├── shared/
│   ├── knowledge.md    # committed: what the team learned, read and updated by every skill
│   ├── glossary.md     # committed: severity, priority, status and metric meanings
│   ├── writing-style.md # committed: how QA documents are written
│   ├── writing-skills/  # committed, optional: third-party writing skill chosen at setup
│   └── data/, sql/, reports/
└── features/<feature>/
    ├── 1-input/     # spec, ticket, screenshots
    ├── 2-process/   # analysis.md, testcases.md, data/, sql/, sessions/
    └── 3-output/    # reports/, bugs/, evidence/
```

## 🛠️ Develop

```bash
python3 evals/check.py
uv run --no-project --with openpyxl --with python-docx --with pdfplumber --with xlrd --with fpdf2 --with xlwt --with pillow python -m unittest discover -s evals -p 'test_*.py'
python3 evals/set_version.py <x.y.z>   # new release, then update CHANGELOG.md
```

`evals/triggers.json` lists prompts and the skill each one should activate; `python3 evals/run_triggers.py` checks them with Claude Code (uses your account).

## 📄 License

[MIT](LICENSE)
