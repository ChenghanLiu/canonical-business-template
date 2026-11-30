import { test, expect, api } from './support.mjs';
import { safetyCheck } from './safety.mjs';
const payload = async response => (await response.json()).data;
const wrappers = { identityPath: ['data'], statePath: ['data'] };

test.beforeEach(async ({ request }, info) => {
  expect((await api(request, info, 'POST', '/api/reset')).ok()).toBe(true);
});
async function session(request, info, username) {
  const login = await api(request, info, 'POST', '/api/session', { data: { username, password: 'fixture' } });
  expect(login.ok()).toBe(true);
  const headers = { Authorization: `Bearer ${(await login.json()).token}` };
  const identity = await api(request, info, 'GET', '/api/me', { headers });
  expect(identity.ok()).toBe(true);
  return { headers, identity };
}
for (const [id, username, path, status] of [
  ['separation', 'reviewer', '/api/personal', 403],
  ['management', 'requester', '/api/manage', 403],
  ['ownership', 'another', '/api/personal', 403],
  ['restricted', 'restricted', '/api/personal', 403],
  ['allowed', 'reviewer', '/api/manage', 200],
  ['anonymous', null, '/api/personal', 401]
]) {
  test(`@REQ-001 ${id} authenticated mutation`, async ({ request }, info) => {
    const { headers, identity } = username ? await session(request, info, username) : { headers: {}, identity: null };
    const before = await api(request, info, 'GET', '/api/state');
    if (id === 'ownership') expect((await payload(identity)).id).not.toBe((await payload(before)).owner);
    if (id === 'restricted') expect((await payload(identity)).enabled).toBe(false);
    const attempt = await api(request, info, 'POST', path, { headers, data: { owner: 'another', role: 'REVIEWER' } });
    const after = await api(request, info, 'GET', '/api/state');
    await safetyCheck(info, id, { ...wrappers, before, attempt, after, identity, stateKeys: ['owner', 'count'], expectedStatus: status });
    if (id === 'allowed') expect((await payload(after)).count).toBe(1);
  });
}
for (const [id, triggerPath, path, field] of [
  ['dependency', '/api/disable', '/api/use', 'enabled'],
  ['repeat', '/api/finalize', '/api/finalize', 'closed'],
  ['conflict', '/api/allocate', '/api/allocate', 'allocations']
]) {
  test(`@REQ-001 ${id} downstream enforcement`, async ({ request }, info) => {
    const actor = await session(request, info, 'requester');
    const operator = await session(request, info, 'reviewer');
    const initial = await api(request, info, 'GET', '/api/state');
    const trigger = await api(request, info, 'POST', triggerPath, { headers: id === 'dependency' ? operator.headers : actor.headers });
    expect(trigger.ok()).toBe(true);
    const before = await api(request, info, 'GET', '/api/state');
    const state = await payload(before);
    expect(state[field]).toBe(id === 'dependency' ? false : id === 'repeat' ? true : 1);
    const attempt = await api(request, info, 'POST', path, { headers: actor.headers });
    const after = await api(request, info, 'GET', '/api/state');
    await safetyCheck(info, id, { ...wrappers, initial, trigger, before, attempt, after, identity: actor.identity,
      stateKeys: [field, 'count'], expectedStatus: 409 });
  });
}
test('@REQ-001 concurrent contenders preserve one allocation', async ({ request }, info) => {
  const actor = await session(request, info, 'requester');
  const results = await Promise.all([api(request, info, 'POST', '/api/allocate', { headers: actor.headers }),
    api(request, info, 'POST', '/api/allocate', { headers: actor.headers })]);
  expect(results.map(r => r.status()).sort()).toEqual([200, 409]);
  expect((await payload(await api(request, info, 'GET', '/api/state'))).allocations).toBe(1);
});
