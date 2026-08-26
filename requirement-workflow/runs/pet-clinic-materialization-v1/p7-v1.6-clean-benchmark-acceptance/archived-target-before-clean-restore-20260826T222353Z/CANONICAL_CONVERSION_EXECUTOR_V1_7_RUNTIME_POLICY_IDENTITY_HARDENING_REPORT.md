# Canonical Conversion Executor V1.7 Runtime Policy And Identity Hardening Report

Date: 2026-08-26

## Scope

This was a framework hardening pass inside `/Users/liuchenghan/Desktop/canonical-business-template`.

It was not Attempt 10. The generated pet-clinic target at `/Users/liuchenghan/Desktop/pet-clinic-canonical-materialization-v1` was not manually repaired.

The pasted task attachment ended at Part G, item 59 after `VET -> VET`; the implementation covers all concrete requirements present through that point.

## Attempt 9 Evidence Used

Attempt 9 proved that V1.6 role identity materialization was mostly functional:

- OWNER -> `owner1`, `/api/auth/me` role OWNER, landing `/account`
- VET -> `vet1`, `/api/auth/me` role VET, landing `/tasks`
- RECEPTION -> `reception1`, `/api/auth/me` role RECEPTION, landing `/admin`
- ADMIN -> `admin1`, `/api/auth/me` role ADMIN, landing `/admin`

Attempt 9 exposed three P4 hard defects:

- `AUTH_FIRST` was generated but anonymous root still rendered the public canonical homepage.
- Wrong credentials rendered session-expired UX instead of bad-credentials UX.
- Runtime customer surfaces still exposed `Canonical Business Template`, `Canonical Admin`, and the canonical demo tagline.

## V1.7 Changes

Executor version bumped from `1.6` to `1.7`.

Added runtime-sensitive policy evidence with explicit states and probes for:

- `AUTH_ENTRY_POLICY`
- `BAD_CREDENTIALS_POLICY`
- `SESSION_EXPIRED_POLICY`
- `CUSTOMER_PRODUCT_IDENTITY`

Added output artifact:

- `runtime-policy-evidence.yaml`

Added execution result summary fields:

- `runtimePolicyVerified`
- `projectedRuntimePolicyCoverage`
- `authEntryRuntimeVerified`
- `wrongCredentialRuntimeVerified`
- `wrongCredentialClassification`
- `wrongCredentialLocaleKey`
- `sessionExpiredRuntimeVerified`
- `customerIdentityPlanned`
- `customerIdentityGenerated`
- `customerIdentityWired`
- `customerIdentityRuntimeVerified`
- `defaultTemplateIdentityLeakCount`

Added runtime operation:

- `VERIFY_RUNTIME_POLICIES`

For real Docker-backed execution, `TRUE_MATERIALIZER` and `nextPhaseAllowed=P5` now require `runtimePolicyVerified=true`.

## Auth Hardening

The frontend auth pipeline now preserves request context:

- `LOGIN_CREDENTIAL_SUBMISSION`
- `AUTHENTICATED_API_REQUEST`
- `PUBLIC_REQUEST`

Login submission clears stale session state before posting credentials. The global 401 interceptor no longer rewrites login credential failure into session expiration. Login UI uses the structured `authErrorClass` from normalized API errors before falling back to classification.

Router guard hardening clears invalid stale tokens on failed `loadMe()` before evaluating root auth-entry behavior.

## Customer Identity Hardening

P4 now reads approved P3 `productIdentity` and materializes:

- `frontend/src/appMeta.ts`
- `frontend/index.html`
- localized app identity strings in `frontend/src/locales/en-US.ts`
- localized app identity strings in `frontend/src/locales/zh-CN.ts`

If upstream P3 lacks `productIdentity.name`, P4 fails with:

- `UPSTREAM_P3_CUSTOMER_IDENTITY_CONTRACT_GAP`

instead of inventing a customer brand.

## Validator Hardening

The workflow validator now rejects Attempt 9 style false-success states:

- `authEntryPolicy=AUTH_FIRST`, `authEntryMaterialized=true`, `authEntryRuntimeVerified=false`, `status=PASS`, `nextPhaseAllowed=P5`
- `wrongCredentialClassification=SESSION_EXPIRED` when `BAD_CREDENTIALS` is required
- `customerIdentityRuntimeVerified=false` or `defaultTemplateIdentityLeakCount>0` with P5 handoff

The validator also requires `runtime-policy-evidence.yaml` for real runtime-required P4 directories.

## Tests

Executor unit suite:

```text
Ran 151 tests in 277.182s
OK
```

Focused V1.7 regressions added:

- runtime policy success required for P5
- P5 rejects auth-entry runtime mismatch
- P5 rejects wrong credentials classified as session expired
- P5 rejects default template identity leaks
- customer identity materializes app metadata without canonical defaults
- workflow validator rejects Attempt 9 auth false-success state
- workflow validator rejects bad-credential false-success state
- workflow validator rejects identity false-success state

Frontend build:

```text
npm run build
vue-tsc --noEmit && vite build
PASS
```

Warning only: Vite chunk-size warning.

Dry-run CLI:

```text
executorVersion: 1.7
status: PASS
dryRun: true
projectedRuntimePolicyCoverage: 1.0
runtimePolicyVerified: false
nextPhaseAllowed: null
```

Attempt 9 old artifact revalidation under V1.7:

```text
status: FAIL
```

Expected failure codes included missing new runtime-policy fields, `P4_AUTH_ENTRY_RUNTIME_MISMATCH`, `P4_CUSTOMER_IDENTITY_NOT_MATERIALIZED`, and missing `runtime-policy-evidence.yaml`. This is the intended validator false-negative closure for Attempt 9.

## Files Changed

- `requirement-workflow/executor/conversion_executor.py`
- `requirement-workflow/executor/tests/test_conversion_executor.py`
- `requirement-workflow/schemas/execution-result.schema.yaml`
- `requirement-workflow/tools/validate_workflow_artifacts.py`
- `requirement-workflow/executor/README.md`
- `frontend/src/api/http.ts`
- `frontend/src/stores/auth.ts`
- `frontend/src/views/LoginView.vue`
- `frontend/src/router/index.ts`
- `frontend/src/appMeta.ts`
- `frontend/src/main.ts`

## Result

P4 V1.7 now distinguishes generated policy configuration from runtime policy materialization evidence. V1.6 role identity success paths are preserved, while P5 handoff is blocked for the runtime auth and customer identity false-success states found in Attempt 9.
