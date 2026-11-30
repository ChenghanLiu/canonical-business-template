import { test, expect, api } from './support.mjs';
test('@REQ-001 counter API', async ({ request }, info) => {
  const response = await api(request, info, 'GET', '/api/counter');
  expect(response.status()).toBe(200);
  expect((await response.json()).value).toBe(process.env.FIXTURE_FAILURE ? 999 : 0);
  expect((await api(request, info, 'POST', '/api/counter')).status()).toBe(200);
  expect((await api(request, info, 'DELETE', '/api/counter')).status()).toBe(200);
});
