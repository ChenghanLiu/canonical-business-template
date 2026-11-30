# Acceptance Fixture Consistency V1

Implementation / Provider-Free Verification = PASS
Historical Tea Recovery Benchmark = FAIL (unchanged)
Real Provider Calls = 0
Customer Generations = 0

## Confirmed Cause

Reviewed the previous recovery's REPORT.md, machine-result.json, round2 browser
summary/attachments, Functional Floor results, original source and Fixer changes.

- `identity.browser.spec.mjs:6`, test `user account maintenance`, successfully sets
  the shared seeded user's password from `user123` to `browser123` (HTTP200).
- The same test then tries restoring `user123` through `/api/auth/password`.
  This seven-character value violates `ChangePasswordRequest.newPassword`
  `@Size(min=8,max=72)`. `@Valid` rejects the request with400 before entering
  the password update method; it does not restore the account. The first successful
  password change remains effective. No post-cleanup live DB query is claimed:
  the old owned runtime had already been removed.
- The policy originates in Factory starter security defaults, preserved in the
  generated customer DTO. The Chinese customer requirements request registration
  and password changes but do not specify a password length. LoginRequest requires
  nonblank credentials, not an eight-character password: authenticating with a
  seeded legacy password is different from setting a new one.

All seven remaining round2 browser failures were checked individually:

| Failure | Recorded cause |
|---|---|
| User account maintenance | Password restoration HTTP400 |
| User storefront/detail | Subsequent login HTTP401 |
| Recommendations/favorites | Subsequent login HTTP401 |
| Cart/checkout/payment | Subsequent login HTTP401 |
| Tea variety/arts reading | Subsequent login HTTP401 |
| Receipt/review | Subsequent login HTTP401 |
| Administrator product/order/review maintenance | Its disposable-review setup logs in as user/user123 and receives401 |

The six subsequent failures are supported login-state cascades, not six separately
proven product defects. They prevent later assertions from executing, so hidden
independent defects remain possible. Earlier UI Floor/Chart.js and proxy/mapper
access/cache failures were independent problems addressed in prior repair rounds;
this fixture task does not reclassify them. Generic error-mapping/session policy
and historical NOT VERIFIED architecture statements are not newly certified.

## Minimal Correction

The bad test is customer-generated historical source, not a current runner bug.
It remains unchanged. The Factory starter lacked a safe password-mutation example;
the correction supplies one reusable, fixed-identity-API example, not a test rewriter
or dynamic policy/fixture generation framework.

- New `smoke/identity-fixture.mjs` registers one unique disposable identity with
  valid strong credentials within the existing8–72 range. It never changes the
  seeded user or restores a seven-character value through a stricter endpoint.
- The browser example performs an actual UI password change, verifies old-password
  rejection and new-password login, then verifies user/user123 still works.
- `finally` uses the existing administrator update endpoint to disable only the
  returned new identity (ID and username validated), checks the disabled response,
  and independently verifies both original/changed credentials are rejected.
- There is no user-delete API in the starter, so no DELETE endpoint is invented.
  Disabled fixture rows remain until the existing normal owned-runtime reset.
  This is explicit retirement/isolation, not a claim that records were deleted.
- Setup/authentication errors fail immediately. Cleanup HTTP errors or false
  successful responses fail explicitly; AggregateError preserves both the
  original test error and cleanup failure. No retry, shared credential bypass,
  security change, database reset workaround or skipped test is introduced.
- CONTRACTS.md documents the distinction and pattern. Existing read-only examples,
  assertions, support.mjs evidence semantics and Functional Floor rules remain.

## Files Changed

- `starter/frontend/smoke/identity.browser.spec.mjs`
- `starter/frontend/smoke/identity-fixture.mjs` (new fixed identity helper)
- `tests/test_fixture_consistency.py` (new9 behavioral regressions)
- `tests/fixtures/identity-policy.html` (controlled HTTP/Chromium test page)
- `CONTRACTS.md` (fixture convention only)
- This report and `validation/acceptance-fixture-consistency-20261015/` evidence.

No factory/*.py, Provider, Fixer, Builder prompt/image handoff, backend business,
frontend UI, security DTO, seed credentials, API or runtime-reset implementation
was changed. Shared contract guidance changed intentionally; Visual-First
implementation and architecture were not changed.

## Verification

- Focused9/9 PASS: seeded login intact; policy-compliant changes; short-password
  rejection nonmutation; old/new authentication; original failure cleanup;
  explicit cleanup503 and false-success detection; combined errors preserved;
  authentication setup failure creates no identity; real browser failures remain
  FAIL. Two consecutive browser runs pass without resetting shared state.
- Actual starter browser spec ran against controlled HTTP with real Chromium:
  all3 examples PASS, including unchanged account/admin reads and new password
  mutation. This is executable protocol/fixture evidence, not real customer E2E.
- Full Factory V2 provider-free regression:467 tests,0 failures/errors,1 optional
  real-MySQL integration skip,228.658s. Browser, authentication/security,
  Functional Floor, existing-source and Recoverable Failure Routing regressions
  are included and pass. No skipped case is counted as successful.
- Standard gate PASS: Maven offline test/package, frontend typecheck/build,
  starter UI, Compose config, git diff --check. Python AST52 files and Node syntax
  checks PASS; git fsck --full PASS. No Docker runtime or real model was started.
- Initial focused regression harness omitted an undefined JSON field on its
  success path; corrected its test-only serialization to explicit null and reran
  focused/full tests. The initial failed log is retained, not overwritten.

Receipts: `validation/acceptance-fixture-consistency-20261015/summary.json`,
`python-tests.json`, `factory-fixture-focused-final.log`, `preservation.json`
and `final-result.json`.

## Preservation And Limits

Authoritative prior-manifest comparisons confirm unchanged core Factory modules,
prompts, schemas/tools, original tea benchmark, accepted tea customers, requirements
and UI references. Previous recovery experiment contents also hash-identical.
Starter diff is exactly two smoke files; all prior starter business/security/UI/API
files are unchanged. No charging/electronic-tendering/V1/root-template edits,
customer source edits or delivery ZIP operations occurred. The previously missing
ZIP cannot be rehashed; it was not recreated or deleted.

Two-round Fixer budget, strict receipts, role/invariant/negative checks and
acceptance rigor remain unchanged. Builder/Fixer/Finisher/Screenshot-Guided calls0.

This does not retrofit already generated customer tests or claim historical7/7
failures fixed. The small helper follows existing starter identity endpoints and
default policy; customers with different endpoints/policies need a compatible
fixture, not inferred production exceptions. Disabled records await the normal
owned-runtime lifecycle; no broad deletion or retry mechanism was added.

Recommended next validation, NOT executed: in a fresh isolated copy of the
preserved post-repair tea candidate, migrate only its mutable-account test to a
dedicated policy-compliant identity with verified cleanup, preserving assertions
and security rules; then perform native existing-source provider-free acceptance
against a fresh owned real MySQL runtime. Do not overwrite/resume old evidence.

STOP.
