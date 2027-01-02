# 📝 Changelog

Format: [Keep a Changelog](https://keepachangelog.com), versions follow [Semantic Versioning](https://semver.org).

✨ Added · ♻️ Changed · 🐛 Fixed · 🗑️ Removed · ⚠️ Breaking

One version covers the whole plugin: manifests, the 8 skills, their scripts, templates and references.

## [2.11.0] - 2027-01-02 🎥

### ✨ Added
- Capture guides for web, API, mobile and desktop bugs in `qa-report-bug`, and an evidence table with time, device, account role and request ID in the bug report.
- `record_session.py`: a browser the tester drives, saved as video, steps, console, failed requests and a masked HAR (needs Playwright).
- `record_device.py`: screen and log of an Android device or iOS Simulator (Android not tried on a device yet).

### ♻️ Changed
- `send_bug.py` sends videos, traces and archives only with `--reviewed`, because they cannot be masked.

## [2.10.0] - 2027-01-02 ✍️

### ✨ Added
- `qa/shared/writing-style.md`: writing rules, before/after examples and a phrase list every skill follows.
- `tools/qa/check_prose.py`: warns about filler phrases, long dashes, emoji, bold inside sentences and vague words without a number.
- Setup can add a third-party writing skill (humanizer, stop-slop or avoid-ai-writing): after the tester agrees, `install_writing_skill.py` takes Markdown and the licence from a fixed commit, checks every checksum and writes into `qa/shared/writing-skills/`.

## [2.9.0] - 2027-01-02 📊

### ✨ Added
- `tools/qa/convert_table.py`: tables of any Markdown, JSON, CSV or TSV file to Excel (one sheet per table) and the other export formats.
- `--drop <column>` leaves a column out of an export (`convert_table.py`, `db_query.py --out`, `export_testcases.py`); `export_testcases.py --mask` hides sensitive values.

### ♻️ Changed
- `db_query.py --out` masks secrets and personal data in the saved file; `--no-mask` keeps them.

## [2.8.0] - 2027-01-01 📋

### ✨ Added
- MIT license.
- Performance report, checklist report and test strategy templates; the other templates gain result, scope and regression sections.
- Requirement traceability matrix (`trace_coverage.py --matrix`) and UAT sign-off template.
- `qa/shared/glossary.md`: shared severity, priority, status and metric definitions, created by setup.
- Test cases have `Requirement` and `Type` columns; files without them still work.
- Bug report, test plan and release report templates are complete enough to send to a customer (document control, impact, sign-off); sections marked `(optional)` are removed when unused.
- `qa/shared/knowledge.md`: committed lessons file, created by setup, read and updated by every skill.
- `send_bug.py --attach`: files on the Redmine or Jira issue; text files are masked.
- `read_document.py`: comments of Word files; `--images` saves their pictures.
- `api_check.py`: form, multipart and text bodies; `contains`, `headers` and `xml` expectations.
- `mask_evidence.py`: screenshots, through tesseract OCR.
- Tests also run on macOS.
- `evals/run_triggers.py`: checks which skill each prompt of `triggers.json` activates.

### 🐛 Fixed
- Masking covers secrets in XML elements.
- `db_query.py` says to add the database name when a MongoDB URL has none.
- Changelog compare links for 2.3.0 to 2.7.0.

## [2.7.0] - 2026-12-31 🧩

### ✨ Added
- Setup asks the tester step by step, with recommendations from what was detected.
- Team templates in `qa/templates/` replace the built-in ones; `check_setup.py` reports missing profile fields, mismatches and broken templates, and notes templates copied from an older version.
- Guides for mobile, accessibility, and compatibility and i18n testing.

### ♻️ Changed
- The profile records app types, test types, CI and the bug tracker.
- The workspace can be set up before any feature exists.

### 🐛 Fixed
- Detection covers .NET, CI files and Makefile, and reports `mssql` and `mariadb` like the profile.

## [2.6.0] - 2026-12-31 🔍

### ✨ Added
- Blind review of test cases (sub-agent, colleague or self) with a `review.md` template.
- Black, white and grey box methods, test levels and types; example mapping and CRUD matrix.
- Response time percentiles (P50, P95, P97, P99) and load test kinds, with a k6 example.
- Regression selection, risk scoring, SFDIPOT and FEW HICCUPPS.
- Optional Playwright CLI, MCP and Test Agents, with blind review of generated tests.

## [2.5.0] - 2026-12-31 🚀

### ✨ Added
- Import keeps unknown columns as extra columns; merged and two-level headers are read.
- `export_testcases.py`: `--template` fills the team's own workbook; PDF output.
- `read_document.py`: tables in PDF, OCR for scanned PDF (`--ocr`), `.xls`, `.doc` through LibreOffice.
- `har_summary.py`: failed and slow requests of a browser HAR file.
- `send_bug.py`: create a Redmine or Jira issue; previews unless `--send`.
- `db_query.py`: MongoDB (find and aggregate).
- Tests on Windows and Ubuntu in GitHub Actions.

### 🐛 Fixed
- Masking now covers `password: value` lines in notes and bug reports.

## [2.4.0] - 2026-12-31 🔄

### ✨ Added
- `read_document.py`: txt, md, json, csv, tsv, xlsx with metadata, docx, pdf.
- `import_testcases.py`: existing test case files to `testcases.md`.
- `update_status.py`, `report_stats.py`, `trace_coverage.py`: results back into the cases, report numbers, coverage gaps.
- `export_testcases.py`: also docx, tsv, json, md.
- `db_query.py`: MariaDB, SQL Server, Oracle, and `--out` to save the rows.

### ♻️ Changed
- `update_status.py` also takes manual execution logs (`--log`) and `api_check.py` transcripts (`--api`).
- A status such as `automated (fail 2026-12-31)` still counts as automated; report numbers count its result.
- `db_query.py` refuses duplicate column names instead of dropping one.

## [2.3.1] - 2026-12-31 🩹

### 🐛 Fixed
- `api_check.py` no longer follows redirects: a 3xx is reported as the status, and `Authorization` is not sent on to another URL.
- `check_testcases.py` reports a mistyped case ID (`TC_LOGIN_002`, `LOGIN-002`) instead of skipping the row.
- A test case row with an unescaped `|` stops with a message; export no longer writes shifted columns.
- Text under the tables of `qa-learn-automation/references/roadmap.md` no longer renders as a table row.
- Unused imports.

### 🗑️ Removed
- `common/` and `evals/sync_common.py`. The workspace rules are edited in each `SKILL.md`; `evals/check.py` fails when they differ.

## [2.3.0] - 2026-12-31 🧰

### ♻️ Changed
- Shared programs moved to `tools/qa/`: `db_query.py`, `mask_evidence.py`, `masking.py`, `testcase_table.py`.
  Skills and their scripts use them from there.
- ⚠️ **Breaking for manual installs:** copy `tools/qa` next to `skills/`. A single copied skill folder is no longer enough.
- `common/` now holds only the workspace rules.

### 🐛 Fixed
- `docs/architecture.md` was missing from the repository (ignored by a global git ignore rule).

## [2.2.0] - 2026-12-31 🧹

### ✨ Added
- `common/`: one source for the workspace rules, the masking code and the test case table parser.
- `evals/sync_common.py` copies them into the skills; `evals/check.py` fails when a copy differs.

### 🗑️ Removed
- Playwright starter of `qa-automate-ui-tests`. The skill now uses `npm init playwright@latest`.

## [2.1.0] - 2026-12-31 🧩

### ✨ Added
- Scripts: `detect_project.py`, `init_workspace.py` (setup); `check_testcases.py`, `export_testcases.py` (test cases);
  `api_check.py`, `make_test_data.py` (API and database); `check_ui_tests.py` (UI); `summarize_results.py` (run and report);
  `mask_evidence.py` (bug report); `scan_automation.py` (learning). All accept `--version`.
- Templates: analysis, test plan, test data, setup/verify/cleanup SQL, API check, session, execution log, release report,
  retest, automation backlog, learning plan.
- References: design techniques, API checklist, SQL cookbook, locators and waits, flaky tests, heuristics, severity and
  priority, investigation, failure triage, test commands by stack, and one login example per skill.
- `docs/architecture.md`, this changelog, `evals/test_scripts.py`, `evals/set_version.py`.

### ♻️ Changed
- All 8 skills: numbered workflows name their script, template and reference.
- Workspace rules: read the template before writing; confirm the target app before the first write request;
  keep helper scripts and raw results in `3-output/evidence/`.
- Setup also ignores `qa/shared/reports/`.

## [2.0.0] - 2026-12-31 🎉

### ✨ Added
- Plugin manifests for Claude Code, Codex and Antigravity.
- 8 skills named after daily QA tasks: `qa-setup-project`, `qa-write-test-cases`, `qa-test-api-database`,
  `qa-automate-ui-tests`, `qa-explore-app`, `qa-run-and-report-tests`, `qa-report-bug`, `qa-learn-automation`.
- `qa/` workspace in the user's project: input, process, output per feature.
- `db_query.py` read-only query for PostgreSQL, MySQL and SQLite; Playwright starter.

### 🗑️ Removed
- Topic skills (`qa-automation`, `qa-framework`, `pom-framework`, `api-sql-testing`, `test-pyramid`, `tool-stack`,
  `daily-qa-tasks`, `90-day-roadmap`, `parameterized-queries`, `injection-prevention`, `chain-of-thought`, `react`,
  `self-consistency`, `prompt-engineering`), their scripts, `automation/` and the old `docs/`.

## [1.0.0]

- First set of topic skills.

[2.11.0]: https://github.com/2tsoftwareapp/qa-skills/compare/v2.10.0...v2.11.0
[2.10.0]: https://github.com/2tsoftwareapp/qa-skills/compare/v2.9.0...v2.10.0
[2.9.0]: https://github.com/2tsoftwareapp/qa-skills/compare/v2.8.0...v2.9.0
[2.8.0]: https://github.com/2tsoftwareapp/qa-skills/compare/v2.7.0...v2.8.0
[2.7.0]: https://github.com/2tsoftwareapp/qa-skills/compare/v2.6.0...v2.7.0
[2.6.0]: https://github.com/2tsoftwareapp/qa-skills/compare/v2.5.0...v2.6.0
[2.5.0]: https://github.com/2tsoftwareapp/qa-skills/compare/v2.4.0...v2.5.0
[2.4.0]: https://github.com/2tsoftwareapp/qa-skills/compare/v2.3.1...v2.4.0
[2.3.1]: https://github.com/2tsoftwareapp/qa-skills/compare/v2.3.0...v2.3.1
[2.3.0]: https://github.com/2tsoftwareapp/qa-skills/compare/v2.2.0...v2.3.0
[2.2.0]: https://github.com/2tsoftwareapp/qa-skills/compare/v2.1.0...v2.2.0
[2.1.0]: https://github.com/2tsoftwareapp/qa-skills/compare/v2.0.0...v2.1.0
[2.0.0]: https://github.com/2tsoftwareapp/qa-skills/compare/95656ab...v2.0.0
