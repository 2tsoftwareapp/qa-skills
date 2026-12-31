---
name: pom-framework
description: Build and maintain a clean Page Object Model for UI automation. Use when creating pages, organizing locators, refactoring tests, or reviewing framework structure for Playwright or Selenium.
---

# Page Object Model Framework

Keep locators and actions inside page classes so tests stay readable and changes are localized.

## Core Rules (non-negotiable)
1. Locators exist only inside page classes.
2. Tests call methods; they never touch raw locators.
3. Never use hard `sleep()`. Rely on auto-waiting (Playwright) or explicit waits.
4. Separate page actions, test data, and configuration.
5. One page class per screen or major component.
6. Test data must be independent (prefer API helpers).

## Recommended structure
```
pages/          # Page objects
api/            # API helpers for data
utils/          # SQL, config, waits, reporting
tests/          # Test files (clean)
data/           # Test data files
config/         # Environment configuration
```

## Playwright example
```typescript
import { Page, Locator } from '@playwright/test';

export class LoginPage {
  readonly username: Locator;
  readonly password: Locator;
  readonly submit: Locator;

  constructor(private page: Page) {
    this.username = page.getByLabel('Username');
    this.password = page.getByLabel('Password');
    this.submit = page.getByRole('button', { name: 'Login' });
  }

  async login(user: string, pass: string) {
    await this.username.fill(user);
    await this.password.fill(pass);
    await this.submit.click();
  }
}
```

## Reflection Checklist (run before merging or finishing)
- [ ] No locators inside test files
- [ ] Methods are small and intention-revealing
- [ ] No hard sleeps anywhere
- [ ] Test data is created independently (preferably via API)
- [ ] Configuration is externalized
- [ ] Tests can run in parallel without shared state
- [ ] Page objects do not contain assertions (assertions stay in tests)

## Anti-patterns
- Locators or waits buried in test files
- God page classes that do too much
- Hard-coded credentials or URLs
- Shared mutable test data
