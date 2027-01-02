# Architecture

## Goals
- One source of skills for Claude Code, Codex and Antigravity.
- Works in any repository: stack facts come from `qa/profile.md` or detection, not from the skill text.
- Usable by a manual tester, with a path to automation.

## Packaging

```mermaid
flowchart LR
  T["tools/qa/"] -. used by .-> S
  S["skills/"] --> C[".claude-plugin/<br/>plugin.json, marketplace.json"] --> CC["Claude Code"]
  S --> P["plugin.json<br/>Agent Plugins 1.0.0"]
  P --> M[".agents/plugins/marketplace.json"] --> CX["Codex"]
  P --> AG["Antigravity"]
```

## Daily flow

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

`qa-setup-project` runs once per repository and writes the profile every other skill reads.

## Memory

| What is remembered | Where | Shared through git |
|---|---|---|
| Project setup | `qa/profile.md`, `qa/templates/` | yes |
| Cases and their status | `2-process/` | yes |
| Severity, priority, status and metric meanings | `qa/shared/glossary.md` | yes |
| Writing rules and filler phrases to avoid | `qa/shared/writing-style.md` | yes |
| Extra writing skill the tester agreed to (third party) | `qa/shared/writing-skills/<name>/` | yes |
| Lessons: business rules, risk areas, recurring bugs, environment traps | `qa/shared/knowledge.md` | yes |
| Bugs, reports, evidence | `3-output/` | no, may contain real data |

Every skill reads `knowledge.md` after the profile and adds verified facts before finishing. It is one plain file, so the team reviews changes in the diff; no memory service is needed.

## Anatomy of a skill

```mermaid
flowchart TB
  D["description<br/>always loaded"] --> M["SKILL.md<br/>loaded when the skill is chosen:<br/>workflow and decisions"]
  M --> R["references/<br/>knowledge, read when a step needs it"]
  M --> A["assets/<br/>templates copied into qa/"]
  M --> X["scripts/<br/>run, not read"]
```

| Part | Holds | Rule |
|---|---|---|
| SKILL.md | when to use, inputs, numbered workflow, output, edge cases, done | under 500 lines |
| references/ | techniques, checklists, one worked example | one level deep |
| assets/ | templates of the documents a tester hands over | every one is used by a workflow step |
| scripts/ | work that must give the same result every time: detect, create, check, convert, mask, summarize | stdlib Python where possible |
| tools/qa/ (outside the skills) | programs and modules that more than one skill or workflow can use | called as `<skill-dir>/../../tools/qa/`, installed next to `skills/` |

## Daily tasks and templates

| Daily task | Skill | Template | Output |
|---|---|---|---|
| Start on a project | `qa-setup-project` | profile.md | `qa/profile.md` |
| Read a spec, ask the BA | `qa-write-test-cases` | analysis.md | `2-process/analysis.md` |
| Plan a sprint or release | `qa-write-test-cases` | test-plan.md | `qa/shared/reports/` |
| Write test cases | `qa-write-test-cases` | testcases.md | `2-process/testcases.md` |
| Response time and load | `qa-test-api-database` | none | `3-output/evidence/` |
| Review test cases blind | `qa-write-test-cases` | review.md | `2-process/review.md` |
| Prepare test data | `qa-test-api-database` | test-data.md | `2-process/data/` |
| Check data with SQL | `qa-test-api-database` | setup.sql, verify.sql, cleanup.sql | `2-process/sql/` |
| Test an API | `qa-test-api-database` | api-check.json | `3-output/evidence/` |
| Automate a case | `qa-automate-ui-tests` | none | repository test folder |
| Explore | `qa-explore-app` | session.md | `2-process/sessions/` |
| Run cases by hand | `qa-run-and-report-tests` | execution-log.md | `3-output/reports/` |
| Daily report | `qa-run-and-report-tests` | report.md | `3-output/reports/` |
| Release report | `qa-run-and-report-tests` | release-report.md | `qa/shared/reports/` |
| Requirement traceability | `qa-run-and-report-tests` | traceability.md | `3-output/reports/` |
| UAT sign-off | `qa-run-and-report-tests` | uat-signoff.md | `qa/shared/reports/` |
| Checklist report | `qa-run-and-report-tests` | checklist-report.md | `3-output/reports/` |
| Performance report | `qa-test-api-database` | performance-report.md | `3-output/reports/` |
| Test strategy | `qa-write-test-cases` | test-strategy.md | `qa/shared/reports/` |
| Report a bug | `qa-report-bug` | bug-report.md | `3-output/bugs/` |
| Retest a fix | `qa-report-bug` | retest.md | `3-output/bugs/` |
| Choose what to automate | `qa-learn-automation` | automation-backlog.md | `qa/shared/` |
| Plan learning | `qa-learn-automation` | learning-plan.md | `qa/shared/` |

## Scripts

| Script | Skill | Does |
|---|---|---|
| check_setup.py | setup | profile gaps and team template problems, read-only |
| detect_project.py | setup | stack, test tools, database, env names (never values) |
| init_workspace.py | setup | folders, profile, ignore rules |
| check_testcases.py | write cases | duplicate IDs, empty or vague expected results |
| import_testcases.py | write cases | existing test case files to testcases.md |
| export_testcases.py | write cases | xlsx, docx, csv, tsv, json, md |
| update_status.py | run/report | JUnit results into the Status column |
| report_stats.py | run/report | counts for daily and release reports |
| trace_coverage.py | run/report | rules without case, automated cases without test |
| har_summary.py | report bug | failed and slow requests of a HAR file |
| record_session.py | report bug | web reproduction as video, steps, console and requests |
| record_device.py | report bug | screen and log of Android or iOS Simulator |
| send_bug.py | report bug | Redmine or Jira issue, preview unless --send |
| http_safe.py | shared (tools/qa) | HTTP without redirects |
| read_document.py | shared (tools/qa) | any supported file to Markdown or JSON |
| write_table.py | shared (tools/qa) | one table to any output format |
| convert_table.py | shared (tools/qa) | tables of a Markdown, JSON or CSV file to Excel and the other formats |
| check_prose.py | shared (tools/qa) | filler prose in documents, as warnings |
| install_writing_skill.py | setup project | one reviewed third-party writing skill, pinned and checksummed |
| make_test_data.py | API/DB | boundary and unique values |
| api_check.py | API/DB | run JSON checks, masked transcript |
| db_query.py | shared (tools/qa) | one read-only query |
| check_ui_tests.py | UI | fixed sleeps, locators in tests, missing case ID |
| summarize_results.py | run/report | JUnit XML counts, flaky detection |
| mask_evidence.py | shared (tools/qa) | mask secrets and personal data |
| scan_automation.py | learn | automated vs not, next candidates |

## The closed loop

```mermaid
flowchart LR
  F["Excel, CSV, Word, PDF, JSON, text"] --> READ["read_document.py<br/>import_testcases.py"]
  READ --> TC[("testcases.md")]
  TC --> CHECK["check_testcases.py"]
  CHECK --> EXEC["api_check.py, project tests, manual run"]
  EXEC --> UP["update_status.py"]
  UP --> TC
  TC --> REP["report_stats.py<br/>trace_coverage.py"]
  REP --> OUT["export_testcases.py<br/>xlsx, docx, csv, tsv, json, md"]
  OUT -. back from BA or customer .-> READ
```

## Formats

| Format | Read | Write | Notes |
|---|---|---|---|
| txt, log, md | yes | md | |
| json, jsonl | yes | json | a list of objects is read as a table |
| csv, tsv | yes | yes | |
| xlsx, xlsm | yes | xlsx | reads sheets, hidden and merged cells, comments, links, lists, formulas |
| docx | yes | docx | paragraphs, headings, tables and comments; `--images` saves the pictures |
| pdf | text and tables | pdf | scanned pages need `--ocr`; written PDF needs a system font (`QA_PDF_FONT`) |
| xls | yes | no | merged cells and comments |
| doc | through LibreOffice | no | without LibreOffice: save as docx |

## Databases

PostgreSQL, MySQL, MariaDB, SQLite, SQL Server, Oracle, MongoDB (find and aggregate only; a read-only account protects the data). The table with URL and driver is in `qa-test-api-database`. PostgreSQL, MySQL, MariaDB and Oracle queries run in a read-only session; SQL Server has none, so there a keyword check and a read-only account protect the data.

## Decisions

| Decision | Reason | Cost |
|---|---|---|
| Skills split by daily task, not by topic | the request names a task | some knowledge is read by one skill only |
| Shared programs in `tools/qa/`, the same workspace rules written in each SKILL.md | one copy of the code; the agent still reads the rules with the skill | copying a single skill folder is not enough: `tools/qa` must be installed next to `skills/` |
| One release version for the whole plugin, listed in CHANGELOG.md | users install the plugin as one unit | a script changed alone still gets the new number |
| Case ID links case, test, result and bug | traceability from manual to automated | IDs are never renumbered |
| Database access read-only | a QA helper must not change data | setup and cleanup SQL are run by the tester |
| Feature folders with input, process, output | one place per feature | cross-feature files go to `qa/shared/` |

## Checks

`python3 evals/check.py` (structure), `python3 -m unittest discover -s evals -p 'test_*.py'` (scripts), `evals/triggers.json` with `evals/run_triggers.py` (skill selection, run by hand).

## Project fit

- Setup is a question flow: the tester picks answers, the agent runs the scripts.
- `qa/profile.md` is the only configuration; `qa/templates/<name>` overrides a built-in template.

## Review and methods

- Reviews are blind: the reviewer lists what to test from the source before seeing the cases, by a sub-agent when the harness can delegate, so no harness-specific agent files are shipped.
- Black, white and grey box, levels and types: `qa-write-test-cases`; percentiles and load tests: `qa-test-api-database`.

## Limits
- Masking is pattern based. In images it hides only what tesseract reads, so each image needs a look.
- `api_check.py` handles HTTP only (JSON, form, multipart, XML and text).
- MySQL, MariaDB, MongoDB and SQL Server connections were tried by hand against real servers; CI does not run against any of them.
- `send_bug.py` was tried by hand against Jira Cloud and Redmine 6; CI tests it against a fake server only.
