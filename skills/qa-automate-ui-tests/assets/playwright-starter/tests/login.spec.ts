import { test, expect } from '@playwright/test';
import { LoginPage } from '../pages/login-page';

// Sample: adapt the labels in LoginPage and the expected page to your app.
test('TC-LOGIN-001 valid user signs in', async ({ page }) => {
  const user = process.env.TEST_USER;
  const password = process.env.TEST_PASSWORD;
  if (!user || !password) throw new Error('Set TEST_USER and TEST_PASSWORD');

  const loginPage = new LoginPage(page);
  await loginPage.goto();
  await loginPage.login(user, password);

  await expect(loginPage.submit).toBeHidden();
});
