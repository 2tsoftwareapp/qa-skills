import { test, expect } from '@playwright/test';
import { LoginPage } from '../pages/login-page';
import { UserApi } from '../api/user-api';
import { SqlHelper } from '../utils/sql-helper';

test.describe('Login', () => {
  let userApi: UserApi;
  let sql: SqlHelper;
  let userId: string;
  const email = `test-${Date.now()}@example.com`;
  const password = 'Pass123!';

  test.beforeAll(async () => {
    userApi = new UserApi();
    sql = new SqlHelper();
    await sql.connect();

    const user = await userApi.createUser({ email, password });
    userId = user.id;
  });

  test.afterAll(async () => {
    if (userId) await userApi.deleteUser(userId);
    await sql.disconnect();
  });

  test('should login with valid credentials', async ({ page }) => {
    const loginPage = new LoginPage(page);
    await loginPage.goto();
    await loginPage.login(email, password);

    await expect(page).toHaveURL(/dashboard/);

    // Verify via SQL
    const rows = await sql.query(
      'SELECT last_login FROM users WHERE id = $1',
      [userId]
    );
    expect(rows[0].last_login).toBeTruthy();
  });
});
