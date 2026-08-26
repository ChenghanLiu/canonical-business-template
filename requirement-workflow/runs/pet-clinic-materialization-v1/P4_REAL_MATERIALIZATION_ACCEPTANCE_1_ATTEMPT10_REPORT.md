# P4 Real Materialization Acceptance 1 - Attempt 10 Report

## Scope

- Framework source: `/Users/liuchenghan/Desktop/canonical-business-template`
- Target customer project: `/Users/liuchenghan/Desktop/pet-clinic-canonical-materialization-v1`
- Acceptance lineage: `/Users/liuchenghan/Desktop/canonical-business-template/requirement-workflow/runs/pet-clinic-materialization-v1`
- Executor: Canonical Conversion Executor V1.7
- Mode: real execution, acceptance only
- Functional framework code changes during Attempt 10: 0
- Generated customer functional code manual patches during Attempt 10: 0

The pasted instruction attachment available to this run ended at Part K item 75 after `Generated/Synthetic Demo Images: 0`; no missing tail requirements were invented.

## Entry Gates

| Gate | Artifact | Status | Key Evidence |
| --- | --- | --- | --- |
| P1 | `p1/compilation-result.yaml` | PASS | `nextPhaseAllowed: P2`, findings empty |
| P2 V1.1 | `p2-v1.1/mapping-result.yaml` | PASS | 25/25 required capabilities mapped, ratio 1.0, explicit role coverage 1.0 |
| P3 V1.1 | `p3-v1.1/planning-result.yaml` | PASS | `nextPhaseAllowed: P4`, locale `zh-CN`, build spec loss count 0, generated media planned count 0 |
| P4 V1.7 Dry Run | `p4-v1.7-attempt10-dry-run/execution-result.yaml` | PASS | 212 projected operations, TRUE_MATERIALIZER, auth-first/customer identity/role materialization planned |

## Frozen Framework Hash Check

Pre-run and post-run hashes matched for the frozen files below:

- `requirement-workflow/executor/conversion_executor.py`
- `requirement-workflow/schemas/execution-result.schema.yaml`
- `config/runtime-stack.yaml`
- `frontend/src/config/generatedRolePolicy.ts`
- `frontend/src/config/surfacePolicy.ts`
- `frontend/src/api/http.ts`
- `frontend/src/stores/auth.ts`
- `frontend/src/router/index.ts`
- `frontend/src/appMeta.ts`
- `frontend/src/main.ts`
- `requirement-workflow/tools/validate_workflow_artifacts.py`

Framework Changes During Attempt 10 = 0.

## Target Reset

The previous target directory was archived to:

`/Users/liuchenghan/Desktop/pet-clinic-canonical-materialization-v1-attempt9-archive-before-attempt10-20260826`

The old target Docker stack was stopped with volumes removed before real execution.

## Real Execution

Command:

```bash
python3 requirement-workflow/executor/conversion_executor.py \
  --source /Users/liuchenghan/Desktop/canonical-business-template \
  --output /Users/liuchenghan/Desktop/pet-clinic-canonical-materialization-v1 \
  --build-spec requirement-workflow/runs/pet-clinic-materialization-v1/p3-v1.1/customer-build-spec.yaml \
  --product-plan requirement-workflow/runs/pet-clinic-materialization-v1/p3-v1.1/product-plan.yaml \
  --modules requirement-workflow/runs/pet-clinic-materialization-v1/p2-v1.1/module-selection.yaml \
  --role-matrix requirement-workflow/runs/pet-clinic-materialization-v1/p2-v1.1/role-capability-matrix.yaml \
  --extensions requirement-workflow/runs/pet-clinic-materialization-v1/p2-v1.1/domain-extension-plan.yaml \
  --p1-result requirement-workflow/runs/pet-clinic-materialization-v1/p1/compilation-result.yaml \
  --mapping-result requirement-workflow/runs/pet-clinic-materialization-v1/p2-v1.1/mapping-result.yaml \
  --planning-result requirement-workflow/runs/pet-clinic-materialization-v1/p3-v1.1/planning-result.yaml \
  --run-dir requirement-workflow/runs/pet-clinic-materialization-v1/p4-v1.7-attempt10-real-execution \
  --media-provider-mode REAL
```

Executor result:

- `status: PASS`
- `nextPhaseAllowed: P5`
- `executorVersion: 1.7`
- `operationCount: 212`
- `materializationLevel: TRUE_MATERIALIZER`
- `runtimeVerified: true`
- `runtimePolicyVerified: true`
- `authEntryPolicy: AUTH_FIRST`
- `wrongCredentialClassification: BAD_CREDENTIALS`
- `customerIdentityRuntimeVerified: true`
- `explicitRuntimeRoleCoverage: 1.0`
- `demoRoleAccountCoverage: 1.0`
- `roleLandingMaterializationCoverage: 1.0`

Execution artifacts:

- `p4-v1.7-attempt10-real-execution/execution-result.yaml`
- `p4-v1.7-attempt10-real-execution/runtime-policy-evidence.yaml`
- `p4-v1.7-attempt10-real-execution/runtime-evidence.yaml`
- `p4-v1.7-attempt10-real-execution/role-materialization-evidence.yaml`
- `p4-v1.7-attempt10-real-execution/seed-manifest.yaml`

## Runtime Policy Evidence

| Policy | Executor Evidence | Independent Browser/API Evidence | Status |
| --- | --- | --- | --- |
| AUTH_FIRST | PASS, root policy wired to `/login` | Clean-origin anonymous navigation to `http://127.0.0.1:8094/` reached `/login` with pet-clinic identity and generated demo accounts | PASS |
| BAD_CREDENTIALS | PASS, `POST /api/auth/login` wrong password classified as `BAD_CREDENTIALS` | Current cache-busted `http://localhost:8094/login?...` displayed `Username or password is incorrect`; no session-expired copy | PASS |
| SESSION_EXPIRED | PASS, invalid bearer token classified as `SESSION_EXPIRED` | Backend invalid-token API returned HTTP 401 and executor runtime policy evidence classified session-expired separately from login submission | PASS |
| CUSTOMER_PRODUCT_IDENTITY | PASS, default template leak count 0 in generated runtime artifacts | Current cache-busted browser pages showed `宠康家宠物医院预约与就诊管理系统`; no `Canonical Business Template` in fresh current bundle pages | PASS |

Browser note: a normal `http://localhost:8094/login` tab initially showed stale cached canonical assets and session-expired copy from a previous acceptance run. Cache-busted navigation loaded the current Docker-served asset `index-BOaW6a17.js`, after which identity, demo accounts, bad-credentials copy, and role landings matched the generated source. This is recorded as an environmental browser-cache artifact, not a P4 V1.7 functional failure.

## Role Materialization

| Role | Username | Password | Display Name | Enabled | Backend Auth | Browser Landing |
| --- | --- | --- | --- | --- | --- | --- |
| OWNER | `owner1` | `user123` | 宠物主人 | true | PASS | `/account` PASS |
| VET | `vet1` | `user123` | 兽医 | true | PASS | `/tasks` PASS |
| RECEPTION | `reception1` | `user123` | 前台 | true | PASS | `/admin` PASS |
| ADMIN | `admin1` | `user123` | 系统管理员 | true | PASS | `/admin` PASS |

Seed and policy locations:

- Backend seed migration: `/Users/liuchenghan/Desktop/pet-clinic-canonical-materialization-v1/backend/src/main/resources/db/migration/V37__customer_role_identity.sql`
- Frontend policy and demo accounts: `/Users/liuchenghan/Desktop/pet-clinic-canonical-materialization-v1/frontend/src/config/generatedRolePolicy.ts`
- Runtime evidence: `p4-v1.7-attempt10-real-execution/role-materialization-evidence.yaml`

## Build And Test Results

| Check | Result |
| --- | --- |
| Backend `mvn test` | PASS, 40 tests run, 0 failures, 0 errors, 0 skipped |
| Backend `mvn package` | PASS, 40 tests run, jar built |
| Frontend `npm run build` | PASS, Vite chunk-size warning only |
| Frontend `VITE_APP_LOCALE=zh-CN npm run build` | PASS, Vite chunk-size warning only |
| Docker compose runtime | PASS, MySQL healthy, backend healthy on 8093, frontend up on 8094 |
| Workflow validator | PASS, findings empty, `nextAllowablePhase: P5` |

## Media And Analytics Checks

| Check | Result |
| --- | --- |
| Generated/Synthetic Demo Images | 0 |
| Runtime hotlinks | 0 |
| Generated synthetic media items | 0 |
| Media provenance file | `/Users/liuchenghan/Desktop/pet-clinic-canonical-materialization-v1/config/demo-media-provenance.yaml` |
| Hardcoded chart datasets | 0 |
| Analytics file | `/Users/liuchenghan/Desktop/pet-clinic-canonical-materialization-v1/config/analytics.yaml` |

## Validator Quality Review

- Did validator correctly guide fixes? Yes for the frozen P4 V1.7 evidence surface; no hard failures were reported after V1.7 execution.
- False positives found? None in Attempt 10.
- False negatives found? None against the current freshly loaded runtime bundle.
- Did a real feature remain broken while validator passed? No current-bundle feature break remained after cache-busted browser verification.
- Evidence understandability: Adequate. The runtime policy evidence identifies generated artifact, wiring point, expected value, observed value, and status.
- Quality caveat: Validator/runtime evidence does not detect stale browser cache from earlier runs on the same port. This is an acceptance-environment hygiene caveat, not a request to build Validator v2.

## Final Acceptance Matrix

| Acceptance Item | Result | Evidence |
| --- | --- | --- |
| Customer identity materialized | PASS | `frontend/src/appMeta.ts`, `frontend/index.html`, current browser title/body |
| Auth-first anonymous entry | PASS | Clean-origin anonymous browser reached `/login` |
| Wrong credentials classified correctly | PASS | Current cache-busted browser displayed `Username or password is incorrect` |
| Session expired separated from bad credentials | PASS | Runtime policy evidence and API invalid-token check |
| Generated role accounts seeded | PASS | `V37__customer_role_identity.sql`, backend `/api/auth/login` + `/api/auth/me` |
| Generated role landings | PASS | Browser: OWNER `/account`, VET `/tasks`, RECEPTION `/admin`, ADMIN `/admin` |
| Backend tests | PASS | 40 tests |
| Backend package | PASS | jar built |
| Frontend build | PASS | default and `zh-CN` builds passed |
| Docker health | PASS | MySQL/backend healthy, frontend up |
| Browser QA | PASS | Current cache-busted bundle verified |
| Console/network QA | PASS | No browser console errors during cache-busted checks; wrong-login UI classified as bad credentials |
| Persistence/runtime services | PASS | Docker DB migration, DB health, backend health, frontend reachability all passed in execution journal |
| Workflow validator | PASS | `{"status":"PASS","findings":[],"extra":{"nextAllowablePhase":"P5"}}` |

## Verdict

- Attempt 10 overall status: PASS
- P4 V1.7 runtime policy acceptance: PASS
- P4 V1.7 customer identity acceptance: PASS
- P4 V1.7 role materialization regression: PASS
- P5 handoff recommended: YES

P4 REAL MATERIALIZATION ACCEPTANCE 1 ATTEMPT 10 PASSED.
