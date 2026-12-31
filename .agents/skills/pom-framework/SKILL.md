---
name: pom-framework
description: Build and maintain a clean Page Object Model (POM) framework for UI automation with Playwright or Selenium. Use when creating pages, organizing locators, writing maintainable tests, or reviewing framework structure.
---

# POM Framework Skill

Create and maintain a clean, scalable Page Object Model for UI automation.

## When to use
- Starting a new automation project
- Adding a new page/screen
- Refactoring locators out of tests
- Reviewing framework quality

## Rules
1. Locators live **only** in Page classes.
2. Tests call methods, never raw locators.
3. No hard `sleep()`. Use Playwright auto-wait or explicit waits.
4. Separate data, config, and actions.
5. One page class per screen/component.

## Structure
```
pages/
  LoginPage.ts
  OrderPage.ts
api/
  UserApi.ts
utils/
  SqlHelper.ts
tests/
  login.spec.ts
```

## Template (Playwright)
```typescript
export class LoginPage {
  constructor(private page: Page) {}

  async login(user: string, pass: string) {
    await this.page.getByLabel('Username').fill(user);
    await this.page.getByLabel('Password').fill(pass);
    await this.page.getByRole('button', { name: 'Login' }).click();
  }
}
```

## Checklist
- [ ] Locators not in test files
- [ ] Methods are readable and focused
- [ ] Independent test data (via API)
- [ ] Config externalized
- [ ] Parallel-friendly (no shared state)
