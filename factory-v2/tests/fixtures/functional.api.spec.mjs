import { test, expect, api, operation, happyPath, rejected, roleDenied } from './support.mjs';
test('@REQ-001 real CRUD and bounded rejection', async ({request}, info) => {
  const created = await api(request, info, 'POST', '/api/items', {data:{name:'api'}});
  expect((await created.json()).name).toBe('api');
  await operation(info, 'REQ-001', 'CREATE', created);
  const id = (await created.json()).id;
  const read = await api(request, info, 'GET', '/api/items');
  expect((await read.json()).some(x => x.id === id)).toBe(true);
  await operation(info, 'REQ-001', 'READ', read);
  await happyPath(info, 'editing', [created, read]);
  if (process.env.FUNCTIONAL_FAILURE !== 'no-negative') {
    await rejected(info, 'editing', await api(request, info, 'POST', '/api/items', {data:{name:'api'}}), 409);
  }
  const updated = await api(request, info, 'PUT', `/api/items/${id}`, {data:{name:'edited'}});
  expect((await updated.json()).name).toBe('edited');
  await operation(info, 'REQ-001', 'UPDATE', updated);
  const removed = await api(request, info, 'DELETE', `/api/items/${id}`);
  await operation(info, 'REQ-001', 'DELETE', removed);
  expect((await (await api(request, info, 'GET', '/api/items')).json()).some(x => x.id === id)).toBe(false);
});
test('@REQ-001 protected family representative denial', async ({request}, info) => {
  await roleDenied(info, 'admin', 'USER', await api(request, info, 'POST', '/api/admin/process', {headers:{Authorization:'Bearer USER'}}));
  expect((await api(request, info, 'POST', '/api/admin/process', {headers:{Authorization:'Bearer ADMIN'}})).status()).toBe(200);
});
