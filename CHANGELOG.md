# Changelog

Format: [Keep a Changelog](https://keepachangelog.com), versions follow [Semantic Versioning](https://semver.org).

One version covers the whole plugin: manifests, the 8 skills, their scripts, templates and references.

## [2.2.0] - 2026-12-31

### Added
- `common/`: one source for the workspace rules, the masking code and the test case table parser.
- `evals/sync_common.py` copies them into the skills; `evals/check.py` fails when a copy differs.

### Removed
- Playwright starter of `qa-automate-ui-tests`. The skill now uses `npm init playwright@latest`.

## [2.1.0] - 2026-12-31

### Added
- Scripts: `detect_project.py`, `init_workspace.py` (setup); `check_testcases.py`, `export_testcases.py` (test cases);
  `api_check.py`, `make_test_data.py` (API and database); `check_ui_tests.py` (UI); `summarize_results.py` (run and report);
  `mask_evidence.py` (bug report); `scan_automation.py` (learning). All accept `--version`.
- Templates: analysis, test plan, test data, setup/verify/cleanup SQL, API check, session, execution log, release report,
  retest, automation backlog, learning plan.
- References: design techniques, API checklist, SQL cookbook, locators and waits, flaky tests, heuristics, severity and
  priority, investigation, failure triage, test commands by stack, and one login example per skill.
- `docs/architecture.md`, this changelog, `evals/test_scripts.py`, `evals/set_version.py`.

### Changed
- All 8 skills: numbered workflows name their script, template and reference.
- Workspace rules: read the template before writing; confirm the target app before the first write request;
  keep helper scripts and raw results in `3-output/evidence/`.
- Setup also ignores `qa/shared/reports/`.

## [2.0.0] - 2026-12-31

### Added
- Plugin manifests for Claude Code, Codex and Antigravity.
- 8 skills named after daily QA tasks: `qa-setup-project`, `qa-write-test-cases`, `qa-test-api-database`,
  `qa-automate-ui-tests`, `qa-explore-app`, `qa-run-and-report-tests`, `qa-report-bug`, `qa-learn-automation`.
- `qa/` workspace in the user's project: input, process, output per feature.
- `db_query.py` read-only query for PostgreSQL, MySQL and SQLite; Playwright starter.

### Removed
- Topic skills (`qa-automation`, `qa-framework`, `pom-framework`, `api-sql-testing`, `test-pyramid`, `tool-stack`,
  `daily-qa-tasks`, `90-day-roadmap`, `parameterized-queries`, `injection-prevention`, `chain-of-thought`, `react`,
  `self-consistency`, `prompt-engineering`), their scripts, `automation/` and the old `docs/`.

## [1.0.0]

- First set of topic skills.

[2.2.0]: https://github.com/2tsoftwareapp/qa-skills/compare/v2.1.0...main
[2.1.0]: https://github.com/2tsoftwareapp/qa-skills/compare/v2.0.0...v2.1.0
[2.0.0]: https://github.com/2tsoftwareapp/qa-skills/compare/95656ab...v2.0.0
