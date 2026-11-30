import { browserTest as test, expect } from './support.mjs';
test('@REQ-001 counter UI', async ({ page }) => {
  await page.goto('/');
  await expect(page.getByTestId('value')).toHaveText('0');
  const response = page.waitForResponse(r => r.url().endsWith('/api/counter') && r.request().method() === 'POST');
  await page.getByTestId('increment').click();
  expect((await response).status()).toBe(200);
  await expect(page.getByTestId('value')).toHaveText('1');
  if (process.env.FIXTURE_FAILURE) {
    await page.evaluate(async () => {
      console.error('controlled diagnostic error');
      await fetch('/failure');
      await fetch('http://127.0.0.1:1/unreachable').catch(() => {});
    });
    await expect(page.getByTestId('value')).toHaveText('999', { timeout: 500 });
  }
});
