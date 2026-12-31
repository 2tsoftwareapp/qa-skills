import { test, expect } from '@playwright/test';
import { LoginPage } from '../pages/LoginPage';
import { UserApi } from '../api/UserApi';

test('Login with API-created user', async ({ page, request }) => {
  const userApi = new UserApi(request);

  const user = await userApi.createUser({
    email: `test_${Date.now()}@example.com`,
    password: 'Pass123!',
  });

  const loginPage = new LoginPage(page);
  await page.goto('/login');
  await loginPage.login(user.email, 'Pass123!');

  await expect(page).toHaveURL(/dashboard/);

  await userApi.deleteUser(user.id);
});
