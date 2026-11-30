// Infrastructure examples. Builder replaces/extends tags to match its plan.
import { test, expect, api } from './support.mjs';
test('@REQ-AUTH-01 @REQ-ACCOUNT-01 sign in and read account', async ({ request }, info) => {
  const login = await api(request, info, 'POST', '/api/auth/login', { data: { username: 'user', password: 'user123' } });
  expect(login.status()).toBe(200);
  const token = (await login.json()).data.token;
  const me = await api(request, info, 'GET', '/api/auth/me', { headers: { Authorization: 'Bearer ' + token } });
  expect(me.status()).toBe(200);
  expect((await me.json()).data.username).toBe('user');
});
test('@REQ-USERS-01 administrator can list users', async ({ request }, info) => {
  const login = await api(request, info, 'POST', '/api/auth/login', { data: { username: 'admin', password: 'admin123' } });
  expect(login.status()).toBe(200);
  const response = await api(request, info, 'GET', '/api/admin/users', { headers: { Authorization: 'Bearer ' + (await login.json()).data.token } });
  expect(response.status()).toBe(200);
  expect((await response.json()).data.content.some(user => user.username === 'user')).toBe(true);
});
