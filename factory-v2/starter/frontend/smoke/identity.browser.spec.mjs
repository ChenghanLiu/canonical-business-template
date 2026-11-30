import { browserTest as test, expect, api } from './support.mjs';
import { withDisposableIdentity, preparePasswordChange } from './identity-fixture.mjs';
async function signIn(page, username, password) {
  await page.goto('/login');
  await page.getByTestId('login-username').fill(username);
  await page.getByTestId('login-password').fill(password);
  const response = page.waitForResponse(r => r.url().includes('/api/auth/login') && r.request().method() === 'POST');
  await page.getByTestId('login-submit').click();
  expect((await response).status()).toBe(200);
}
test('@REQ-AUTH-01 @REQ-ACCOUNT-01 @module-account @ui-read account loads backend data', async ({ page }) => {
  await signIn(page, 'user', 'user123');
  await expect(page.getByTestId('account-details')).toContainText('user@example.test');
  await page.reload();
  await expect(page.getByTestId('account-details')).toContainText('user@example.test');
});
test('@REQ-USERS-01 @module-users @ui-read navigate to users', async ({ page }) => {
  await signIn(page, 'admin', 'admin123');
  const response = page.waitForResponse(r => r.url().includes('/api/admin/users'));
  await page.getByTestId('nav-/users').click();
  expect((await response).status()).toBe(200);
  await expect(page.getByRole('cell', { name: 'user@example.test', exact: true })).toBeVisible();
});

test('@REQ-ACCOUNT-01 @module-account password change uses isolated policy-compliant credentials', async ({ page, request }, info) => {
  await withDisposableIdentity(request, info, async identity => {
    await signIn(page, identity.username, identity.password);
    await preparePasswordChange(identity, {
      ready: () => expect(page.getByTestId('account-details')).toContainText(identity.email),
      current: page.getByTestId('current-password'), next: page.getByTestId('new-password')
    });
    const response = page.waitForResponse(r => new URL(r.url()).pathname === '/api/auth/password' && r.request().method() === 'PUT');
    await page.getByTestId('change-password').click();
    expect((await response).status(), 'Password-change UI must receive success').toBe(200);
    const oldLogin = await api(request, info, 'POST', '/api/auth/login', {
      data: { username: identity.username, password: identity.password }
    });
    expect(oldLogin.status(), 'Previous password must no longer authenticate').toBe(401);
    await page.getByTestId('logout').click();
    await signIn(page, identity.username, identity.nextPassword);
    await expect(page.getByTestId('account-details')).toContainText(identity.email);
  });
  // Verify the seeded account was not used as mutable password-test state.
  await signIn(page, 'user', 'user123');
  await expect(page.getByTestId('account-details')).toContainText('user@example.test');
});
