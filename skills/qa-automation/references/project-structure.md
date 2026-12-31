# Recommended Project Structure

When applying the QA Automation framework to any project, organize automation as follows:

```
<project>/
├── tests/
│   ├── e2e/                 # Thin UI tests only (critical journeys)
│   └── api/                 # API-level tests
├── pages/                   # Page Object Model classes
├── api/                     # API helpers for data setup and cleanup
├── utils/
│   └── sql-helper.ts       # Parameterized SQL helper
├── data/                    # Optional static fixtures
├── playwright.config.ts
└── .env
```

## Rules

- Locators live only in `pages/`.
- Tests in `tests/` call page methods or API helpers; they never contain raw locators.
- Data creation and cleanup happen through `api/` helpers.
- SQL queries go through the parameterized helper in `utils/`.
- Configuration stays in `.env` or config files, never hard-coded.

## Why this structure

- Changes to a screen stay inside one page class.
- Tests remain readable and stable.
- Data is independent, enabling parallel execution.
- Backend verification is first-class, not an afterthought.
