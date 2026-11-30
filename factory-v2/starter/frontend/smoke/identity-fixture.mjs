import { randomUUID } from 'node:crypto';
import { api, expect } from './support.mjs';

async function successful(request, info, method, path, options) {
  const response = await api(request, info, method, path, options);
  expect(response.status(), `Identity fixture ${method} ${path}`).toBe(200);
  return (await response.json()).data;
}

// This fixed identity fixture follows the starter contract, not inferred policy.
// Existing seven-character demo passwords are login-only, never reset targets.
export const STARTER_PASSWORD_POLICY = Object.freeze({ minLength: 8, maxLength: 72 });
export async function withDisposableIdentity(request, info, exercise, { passwordPolicy = STARTER_PASSWORD_POLICY } = {}) {
  const { minLength, maxLength } = passwordPolicy;
  if (!Number.isInteger(minLength) || !Number.isInteger(maxLength) || minLength < 8 || maxLength > 72 || minLength > maxLength)
    throw new Error('Explicit fixture policy must fit the starter 8-72 baseline; adapt incompatible customer contracts separately');
  const suffix = randomUUID().replaceAll('-', '');
  const length = Math.min(maxLength, Math.max(minLength, 43));
  const password = prefix => (prefix + suffix.repeat(3)).slice(0, length);
  const identity = { username: `fixture${suffix}`, password: password('Aa7!Old-'),
    nextPassword: password('Bb8!New-'), email: `fixture${suffix}@example.test`, displayName: 'Fixture user' };
  const admin = await successful(request, info, 'POST', '/api/auth/login', {
    data: { username: 'admin', password: 'admin123' }
  });
  const user = await successful(request, info, 'POST', '/api/auth/register', { data: {
    username: identity.username, password: identity.password, email: identity.email, displayName: identity.displayName
  } });
  let failure;
  try {
    expect(Number.isSafeInteger(user.id) && user.id > 0 && user.username === identity.username,
      'Disposable registration must return its own identity').toBe(true);
    await exercise(identity);
  } catch (error) { failure = error; throw error; }
  finally {
    try {
      // Starter has no user-delete API. Retire only this new account and verify
      // rejection; owned runtime reset later removes its retained demo records.
      expect(Number.isSafeInteger(user.id) && user.id > 0 && user.username === identity.username,
        'Cannot clean up an unknown account').toBe(true);
      const retired = await successful(request, info, 'PUT', `/api/admin/users/${user.id}`, {
        headers: { Authorization: `Bearer ${admin.token}` }, data: { enabled: false }
      });
      expect(retired.enabled, 'Disposable account cleanup must disable the account').toBe(false);
      for (const password of [identity.password, identity.nextPassword]) {
        const rejected = await api(request, info, 'POST', '/api/auth/login', { data: { username: identity.username, password } });
        expect(rejected.status(), 'Cleaned-up fixture credentials must be rejected').toBe(401);
      }
    } catch (cleanup) {
      throw new AggregateError([failure, cleanup].filter(Boolean),
        `Identity fixture cleanup failed for ${identity.username}; shared demo credentials were not modified`);
    }
  }
}

// Readiness is a customer UI observation, never an inferred endpoint or sleep.
export async function preparePasswordChange(identity, { ready, current, next }) {
  expect(typeof ready, 'Declare the account form initialization signal').toBe('function');
  await ready();
  await current.fill(identity.password);
  await next.fill(identity.nextPassword);
  await expect(current).toHaveValue(identity.password);
  await expect(next).toHaveValue(identity.nextPassword);
}
