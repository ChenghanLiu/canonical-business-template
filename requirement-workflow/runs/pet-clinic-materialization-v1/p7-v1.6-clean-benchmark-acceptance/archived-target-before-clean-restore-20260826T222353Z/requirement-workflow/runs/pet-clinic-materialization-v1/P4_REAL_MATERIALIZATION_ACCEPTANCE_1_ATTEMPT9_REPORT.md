# P4 Real Materialization Acceptance 1 - Attempt 9 Report

Framework source: `/Users/liuchenghan/Desktop/canonical-business-template`
Target project: `/Users/liuchenghan/Desktop/pet-clinic-canonical-materialization-v1`
Run directory: `/Users/liuchenghan/Desktop/canonical-business-template/requirement-workflow/runs/pet-clinic-materialization-v1/p4-v1.6-attempt9-real-execution`
Date: 2026-08-26

## Verdict

P4_V1_6_ROLE_MATERIALIZATION = FAIL
ATTEMPT_9_FULL_ACCEPTANCE = FAIL

NO - P4 V1.6 ROLE/AUTH FRAMEWORK FAILURE

Attempt 9 did not modify frozen framework implementation files. The V1.6 executor produced a PASS result and complete static role evidence, but independent browser acceptance found hard auth/runtime UX failures:

- Anonymous `/` rendered the public canonical homepage instead of redirecting to `/login` under `AUTH_FIRST`.
- Wrong login credentials displayed a session-expired message instead of the required bad-credentials classification.
- Customer-visible canonical identity remained in the runtime UI.

## Frozen Framework Integrity

Framework changes during Attempt 9: 0

Frozen file hashes matched pre-execution values after the run:

| File | SHA-256 |
| --- | --- |
| `requirement-workflow/executor/conversion_executor.py` | `82abc1eaacf7b0c67071b796df0222446415b3cfe113de7ac4e47c6a52e0f712` |
| `requirement-workflow/schemas/execution-result.schema.yaml` | `f76393b83f35a5ab2381fccec2640643fde40612665789efbd7120da0638a52f` |
| `config/runtime-stack.yaml` | `cb93f7027f1b0022f7cc18375a6c19d0c73ddc6bec8284ff386e79eafd334a1f` |
| `frontend/src/config/generatedRolePolicy.ts` | `6e417d6a1578a050179a9843c2ba799cfc7f3928ff4e0440288e037ec6c37507` |
| `frontend/src/config/surfacePolicy.ts` | `564db978718960596bee781316a8090fd200d8168d07dc1c42bf0df020eac025` |
| `frontend/src/api/http.ts` | `5def54cdce1ea40d0e18c1b8372ac629d1659b0ad5e7c25a3eddd35a16403a43` |
| `requirement-workflow/tools/validate_workflow_artifacts.py` | `7e25828e80c799d8e90e97f089e39421f70190486639f1ae4191f5e68d2ea9f3` |

## Execution Result

Command executed:

```bash
python3 requirement-workflow/executor/conversion_executor.py --source /Users/liuchenghan/Desktop/canonical-business-template --output /Users/liuchenghan/Desktop/pet-clinic-canonical-materialization-v1 --build-spec requirement-workflow/runs/pet-clinic-materialization-v1/p3-v1.1/customer-build-spec.yaml --product-plan requirement-workflow/runs/pet-clinic-materialization-v1/p3-v1.1/product-plan.yaml --modules requirement-workflow/runs/pet-clinic-materialization-v1/p2-v1.1/module-selection.yaml --role-matrix requirement-workflow/runs/pet-clinic-materialization-v1/p2-v1.1/role-capability-matrix.yaml --extensions requirement-workflow/runs/pet-clinic-materialization-v1/p2-v1.1/domain-extension-plan.yaml --p1-result requirement-workflow/runs/pet-clinic-materialization-v1/p1/compilation-result.yaml --mapping-result requirement-workflow/runs/pet-clinic-materialization-v1/p2-v1.1/mapping-result.yaml --planning-result requirement-workflow/runs/pet-clinic-materialization-v1/p3-v1.1/planning-result.yaml --run-dir requirement-workflow/runs/pet-clinic-materialization-v1/p4-v1.6-attempt9-real-execution --media-provider-mode REAL
```

Executor output: `Canonical Conversion Executor V1.6: PASS`

Key result fields from `execution-result.yaml`:

| Metric | Value |
| --- | --- |
| `status` | `PASS` |
| `operationCount` | `211` |
| `runtimeOperationsPlanned` | `8` |
| `runtimeOperationsPassed` | `8` |
| `runtimeOperationsFailed` | `0` |
| `runtimeOperationsSkippedDependency` | `0` |
| `runtimeOperationsEnvironmentBlocked` | `0` |
| `semanticMaterializationVerified` | `true` |
| `runtimeVerified` | `true` |
| `materializationEvidenceComplete` | `true` |
| `materializationLevel` | `TRUE_MATERIALIZER` |
| `nextPhaseAllowed` | `P5` |
| `findings` | `[]` |

## Role/Auth Evidence

Static/generated V1.6 evidence:

| Requirement | Result |
| --- | --- |
| Explicit Roles Planned | 4 |
| Explicit Roles Materialized | 4 |
| `explicitRuntimeRoleCoverage` | 1.0 |
| Unapproved Runtime Role Collapse Count | 0 |
| Demo Roles Required | 4 |
| Demo Roles With Working Accounts | 4 |
| `demoRoleAccountCoverage` | 1.0 |
| Roles With Planned Landing | 4 |
| Roles With Materialized Landing | 4 |
| `roleLandingMaterializationCoverage` | 1.0 |
| `authEntryPolicy` | `AUTH_FIRST` |
| `authEntryMaterialized` | `true` |

Generated policy file evidence: target `frontend/src/config/generatedRolePolicy.ts`

| Role | Runtime role | Demo username | Demo password | Display name | Enabled | Landing |
| --- | --- | --- | --- | --- | --- | --- |
| OWNER | OWNER | `owner1` | `user123` | 宠物主人 | true | `/account` |
| VET | VET | `vet1` | `user123` | 兽医 | true | `/tasks` |
| RECEPTION | RECEPTION | `reception1` | `user123` | 前台 | true | `/admin` |
| ADMIN | ADMIN | `admin1` | `user123` | 系统管理员 | true | `/admin` |

Database and backend API checks confirmed all four generated demo accounts can log in and `/api/auth/me` returns the expected generated roles.

Browser login/landing checks:

| Role | Login | Expected landing | Actual landing | Status |
| --- | --- | --- | --- | --- |
| OWNER | `owner1 / user123` | `/account` | `/account` | PASS |
| VET | `vet1 / user123` | `/tasks` | `/tasks` | PASS |
| RECEPTION | `reception1 / user123` | `/admin` | `/admin` | PASS |
| ADMIN | `admin1 / user123` | `/admin` | `/admin` | PASS |

## Hard Acceptance Failures

### 1. AUTH_FIRST is not honored by anonymous root

Expected: anonymous `http://localhost:8094/` redirects to `/login`.

Actual browser evidence:

```text
url: http://localhost:8094/
title: Canonical Business Template
body starts:
Menu
C
Canonical Business Template
Reusable demo-showcase business system superset.
Explore
Login
CANONICAL MODULE TEMPLATE
Canonical Business Template
...
```

Source evidence:

- Target `frontend/src/config/generatedRolePolicy.ts:19` sets `authEntryPolicy = 'AUTH_FIRST'`.
- Target `frontend/src/router/index.ts:73-77` contains a root guard intended to redirect `/` to `/login`.
- Runtime behavior contradicts the intended policy and is therefore a P4 V1.6 auth materialization failure.

### 2. Wrong credential classification is not rendered correctly

Expected: wrong password is classified and displayed as `BAD_CREDENTIALS`.

Actual browser evidence for `owner1 / wrong`:

```text
url: http://localhost:8094/login
visible message: Your session has expired. Please sign in again.
badCredentialsVisible: false
```

Source evidence:

- Target `frontend/src/views/LoginView.vue:21-23` calls `classifyAuthError(e, 'LOGIN')` and should render `auth.badCredentials` when the class is `BAD_CREDENTIALS`.
- Target `frontend/src/api/http.ts` contains a `BAD_CREDENTIALS` classifier for login 401s.
- Runtime behavior contradicts the required visible auth classification.

### 3. Customer-visible canonical identity remains

Expected: the materialized pet clinic project should not expose canonical/generic product identity to customers.

Actual source and browser evidence:

- Target `frontend/src/appMeta.ts:1-5` still defines:
  - `Canonical Business Template`
  - `Canonical Admin`
  - `Reusable demo-showcase business system superset.`
- Browser root displayed those exact strings.
- Admin pages also displayed generic/canonical admin identity during role landing checks.

## Build, Package, Runtime

| Check | Result |
| --- | --- |
| Backend `mvn test` | PASS, 40 tests |
| Backend `mvn package` | PASS, 40 tests |
| Frontend `npm run build` | PASS, Vite chunk-size warning only |
| Frontend `VITE_APP_LOCALE=zh-CN npm run build` | PASS, Vite chunk-size warning only |
| Docker MySQL | healthy |
| Docker backend | healthy on `localhost:8093` |
| Docker frontend | reachable on `localhost:8094` |
| Runtime services required/started/verified | 3 / 3 / 3 |

## Media and Data Integrity Checks

| Check | Result |
| --- | --- |
| Generated/Synthetic Demo Images | 0 |
| Runtime hotlinked demo media | false in provenance entries inspected |
| Demo media semantic relevance | ACCEPTABLE in provenance entries inspected |
| Hard-coded customer-visible frontend chart datasets | 0 |
| Runtime database dialect | MYSQL |
| Migration version collision count | 0 |
| Seed validation | PASS |
| Magic literal relation count | 0 |

Deep business workflow browser acceptance was not completed after the auth and identity hard failures were confirmed, because Attempt 9 was already acceptance-failed under the frozen-framework rules.

## Validators

Workflow artifact validator command:

```bash
python3 requirement-workflow/tools/validate_workflow_artifacts.py --repo /Users/liuchenghan/Desktop/canonical-business-template --p4-dir requirement-workflow/runs/pet-clinic-materialization-v1/p4-v1.6-attempt9-real-execution --json
```

Workflow artifact validator result:

```json
{
  "status": "PASS",
  "findings": [],
  "extra": {
    "nextAllowablePhase": "P5"
  }
}
```

Conversion Validator v1 command:

```bash
python3 requirement-workflow/tools/validate_conversion.py --project /Users/liuchenghan/Desktop/pet-clinic-canonical-materialization-v1 --spec /Users/liuchenghan/Desktop/pet-clinic-canonical-materialization-v1/docs/productization --output-dir /Users/liuchenghan/Desktop/canonical-business-template/requirement-workflow/runs/pet-clinic-materialization-v1/p4-v1.6-attempt9-real-execution/conversion-validator-v1
```

Conversion Validator v1 result:

| Check | Status | Findings |
| --- | --- | --- |
| Customer Copy | WARNING | 120 |
| Generic Seed Leakage | WARNING | 16 |
| Architecture | PASS | 28 |
| Role Surface | WARNING | 13 |
| Dead Surface Policy | PASS | 25 |
| Action Traceability | SKIPPED | 0 |
| Feature Wiring | WARNING | 9 |
| Media Wiring | WARNING | 9 |
| Spec Traceability | WARNING | 7 |
| Executive Charts | PASS | 0 |
| Build/Test Hooks | SKIPPED | 0 |
| Visual QA | MANUAL_REVIEW | 7 |

Overall: `MANUAL_REVIEW_REQUIRED`

Validator quality observation: the workflow validator correctly confirms the artifact contract and next phase gate, but it produced a false negative relative to runtime browser acceptance because it did not catch the anonymous-root `AUTH_FIRST` failure or the wrong visible login error classification. Conversion Validator v1 did flag customer-copy/generic-surface risks, but did not hard-fail the auth UX defects found in browser QA.

## Files Changed

Functional framework files changed during Attempt 9: none.

Target code manually changed during Attempt 9: none.

Acceptance/report artifacts added or written:

- `/Users/liuchenghan/Desktop/canonical-business-template/requirement-workflow/runs/pet-clinic-materialization-v1/p4-v1.6-attempt9-real-execution/conversion-validator-v1/conversion-validation.json`
- `/Users/liuchenghan/Desktop/canonical-business-template/requirement-workflow/runs/pet-clinic-materialization-v1/p4-v1.6-attempt9-real-execution/conversion-validator-v1/conversion-validation.md`
- `/Users/liuchenghan/Desktop/canonical-business-template/requirement-workflow/runs/pet-clinic-materialization-v1/P4_REAL_MATERIALIZATION_ACCEPTANCE_1_ATTEMPT9_REPORT.md`

## Required Final Status

P4_V1_6_ROLE_MATERIALIZATION = FAIL
ATTEMPT_9_FULL_ACCEPTANCE = FAIL

NO - P4 V1.6 ROLE/AUTH FRAMEWORK FAILURE

P4 REAL MATERIALIZATION ACCEPTANCE 1 ATTEMPT 9 FAILED
