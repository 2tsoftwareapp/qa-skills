<!-- qa-skills locators-and-waits 2.11.0 -->
# Locators and waits

| Prefer | Playwright | Selenium |
|---|---|---|
| Role and name | `getByRole('button', { name: 'Login' })` | accessible name via CSS or XPath on text |
| Label | `getByLabel('Email')` | label then `for` id |
| Test id | `getByTestId('submit')` | `[data-testid="submit"]` |
| CSS last | `locator('.form .primary')` | `By.cssSelector` |

Waits: wait for what the user would see.

| Instead of | Use |
|---|---|
| `waitForTimeout(3000)` | `await expect(locator).toBeVisible()` |
| sleep after save | wait for the response: `page.waitForResponse` started before the click |
| sleep for a list | `await expect(rows).toHaveCount(3)` |
| `time.sleep` (Selenium) | `WebDriverWait(...).until(...)` |
