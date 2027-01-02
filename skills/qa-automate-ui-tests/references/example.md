<!-- qa-skills example 2.11.0 -->
# Example: TC-LOGIN-005

Page object holds locators and actions:

```ts
export class LoginPage {
  constructor(private page: Page) {}
  async goto() { await this.page.goto('/login'); }
  get dashboard() { return this.page.getByRole('heading', { name: 'Dashboard' }); }
  async login(email: string, password: string) {
    await this.page.getByLabel('Email').fill(email);
    await this.page.getByLabel('Password').fill(password);
    await this.page.getByRole('button', { name: 'Login' }).click();
  }
}
```

Test holds data and assertions:

```ts
test('TC-LOGIN-005 correct credentials sign in', async ({ page, request }) => {
  const user = await createUser(request);            // through the API
  const login = new LoginPage(page);
  await login.goto();
  await login.login(user.email, user.password);
  await expect(login.dashboard).toBeVisible();
  await deleteUser(request, user.id);
});
```
