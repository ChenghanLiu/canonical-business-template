// Optional ordinary API assertions; no endpoint, role or workflow interpreter.
import { expect, requestReceipt } from './support.mjs';
export async function safetyCheck(info, check, {
  before, attempt, after, identity = null, identityPath = [], rolesKey = 'roles',
  stateKeys, statePath = [], expectedStatus, initial = null, trigger = null
}) {
  const row = response => requestReceipt(info, response);
  const event = { kind: 'safety', check, before: row(before).id, attempt: row(attempt).id,
    after: row(after).id, identity: identity ? row(identity).id : null,
    identityPath, rolesKey, stateKeys, statePath, expectedStatus,
    initial: initial ? row(initial).id : null, trigger: trigger ? row(trigger).id : null };
  // Attach before assertion so a genuine executed failure retains before/after proof.
  await info.attach('safety', { contentType: 'application/json', body: Buffer.from(JSON.stringify(event)) });
  expect(before.ok()).toBe(true);
  expect(after.ok()).toBe(true);
  expect(attempt.status()).toBe(expectedStatus);
  if (expectedStatus >= 400) {
    let b = await before.json(), a = await after.json();
    for (const key of statePath) { b = b[key]; a = a[key]; }
    for (const key of stateKeys) expect(a[key], `Denied mutation must preserve ${key}`).toEqual(b[key]);
  }
}
