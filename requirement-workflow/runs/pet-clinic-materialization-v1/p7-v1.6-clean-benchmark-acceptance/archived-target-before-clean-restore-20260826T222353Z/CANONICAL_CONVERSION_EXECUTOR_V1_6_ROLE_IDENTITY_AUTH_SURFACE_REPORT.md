# Canonical Conversion Executor V1.6 Role Identity Auth Surface Report

## Scope

Work was limited to `/Users/liuchenghan/Desktop/canonical-business-template`.

This is framework hardening only. No files were modified in `/Users/liuchenghan/Desktop/pet-clinic-canonical-materialization-v1`, and no Attempt 9 customer project was created.

## Attempt 8 Regression Evidence

Attempt 8 reported:

- `P4_V1_5_TRUE_MATERIALIZER = YES`
- `ATTEMPT_8_FULL_ACCEPTANCE = FAIL`
- P2/P3 customer roles: `OWNER`, `VET`, `RECEPTION`, `ADMIN`
- runtime DB/API roles: `USER`, `STAFF`, `ADMIN`
- no working OWNER/VET/RECEPTION runtime accounts
- STAFF landed on generic `/admin`
- USER landed on generic `/account`
- anonymous `/` rendered public homepage instead of login for the pet-clinic auth-first plan
- fresh wrong-password login displayed a session-expired message

## Root Cause

V1.5 preserved role descriptors in `config/role-landings.yaml`, `config/demo-data.yaml`, and role-capability matrix outputs, but it did not materialize P2/P3 explicit roles into the runtime identity/auth stack.

The copied canonical runtime therefore retained baseline `ADMIN`, `STAFF`, and `USER` seeds and frontend assumptions. Planned customer roles were not converted into Flyway role/user rows, demo account credentials, generated frontend landing policy, root auth-entry behavior, or auth error classes.

## Implemented V1.6 Fix

The executor now treats explicit role identity as a first-class P4 runtime materialization surface:

- bumped executor to `1.6`
- added `MATERIALIZE_ROLE_IDENTITY`
- added `role-materialization-evidence.yaml`
- added generated role seed migration planning
- added generated frontend role policy planning
- preserved distinct planned runtime role IDs by default
- rejects unapproved role collapse unless an explicit equivalence contract exists
- derives auth entry policy from P3 `entry.rootBehavior`/`anonymousAccess`
- maps role landing archetypes to concrete routes
- adds one deterministic demo account per required explicit role
- writes role metrics into `execution-result.yaml` and `runtime-evidence.yaml`
- blocks P5 if explicit role coverage, demo account coverage, landing coverage, or auth-entry materialization is incomplete

For pet-clinic V1.6 dry-run evidence:

- `OWNER -> OWNER`
- `VET -> VET`
- `RECEPTION -> RECEPTION`
- `ADMIN -> ADMIN`
- `explicitRuntimeRoleCoverage: 1.0`
- `unapprovedRuntimeRoleCollapseCount: 0`
- `demoRoleAccountCoverage: 1.0`
- `roleLandingMaterializationCoverage: 1.0`
- `authEntryPolicy: AUTH_FIRST`

## Frontend Runtime Fixes

The canonical frontend now supports generated conversion policy:

- `frontend/src/config/generatedRolePolicy.ts` supplies auth entry policy, generated demo accounts, and per-role landing routes.
- `frontend/src/config/surfacePolicy.ts` checks generated runtime-role landings before generic capability fallbacks.
- `frontend/src/router/index.ts` redirects `/` to login or role landing when generated policy is `AUTH_FIRST`.
- `frontend/src/views/LoginView.vue` renders generated demo accounts when present.
- `frontend/src/api/http.ts` classifies auth errors as `BAD_CREDENTIALS`, `SESSION_EXPIRED`, `FORBIDDEN`, `NETWORK_ERROR`, or `UNKNOWN_AUTH_ERROR`.
- zh-CN login 401 now maps to `用户名或密码错误`.

## Validator And Schema Changes

Workflow validator compatibility was updated narrowly:

- allowed `MATERIALIZE_ROLE_IDENTITY`
- allowed V1.6 role/auth controlled errors
- enforces role materialization metrics for P4 PASS/P5 handoff

`execution-result.schema.yaml` now requires the V1.6 role/auth metrics.

## Validator Quality Notes

The new V1.6 gate correctly exposed one false positive during development: `/catalog` was a valid P3-planned fixture route but was initially not included in landing-route existence checks. The verifier now includes P3 `routes` and `roleLandingPages` in addition to canonical runtime routes.

No known false negative remains for the Attempt 8 role-collapse class: explicit role coverage, collapse count, demo account coverage, landing coverage, auth entry materialization, and workflow validator checks all fail hard when incomplete.

## Verification

- Python syntax: `python3 -m py_compile requirement-workflow/executor/conversion_executor.py requirement-workflow/tools/validate_workflow_artifacts.py` passed.
- Frontend build: `npm run build` in `frontend` passed.
- Executor regression suite: `python3 -m unittest requirement-workflow/executor/tests/test_conversion_executor.py` passed, 143 tests.
- Backend tests: `mvn test` in `backend` passed, 26 tests.
- Backend package: `mvn package` in `backend` passed.
- Pet-clinic V1.6 dry-run: `Canonical Conversion Executor V1.6: PASS`.
- P4 artifact validator: `PASS`, no findings.
- P2/P3/P4 cross-phase validator: `PASS`, no findings.

## Generated Evidence Location

Fresh passing dry-run:

`requirement-workflow/runs/pet-clinic-materialization-v1/p4-v1.6-role-identity-dry-run-pass2`

Important artifacts:

- `execution-result.yaml`
- `execution-plan.yaml`
- `execution-journal.yaml`
- `role-materialization-evidence.yaml`
- `runtime-evidence.yaml`

## Files Changed

- `requirement-workflow/executor/conversion_executor.py`
- `requirement-workflow/executor/tests/test_conversion_executor.py`
- `requirement-workflow/executor/README.md`
- `requirement-workflow/schemas/execution-result.schema.yaml`
- `requirement-workflow/tools/validate_workflow_artifacts.py`
- `frontend/src/config/generatedRolePolicy.ts`
- `frontend/src/config/surfacePolicy.ts`
- `frontend/src/router/index.ts`
- `frontend/src/views/LoginView.vue`
- `frontend/src/api/http.ts`
- `frontend/src/locales/en-US.ts`
- `frontend/src/locales/zh-CN.ts`

## Boundaries Preserved

- Did not modify the existing pet-clinic target fixture.
- Did not implement P5/P6/P7.
- Did not add final orchestration.
- Did not redesign V1.5 runtime service graph or semantic parent seed infrastructure.
