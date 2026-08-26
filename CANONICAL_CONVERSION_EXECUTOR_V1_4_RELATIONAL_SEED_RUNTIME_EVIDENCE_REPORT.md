# Canonical Conversion Executor V1.4 Relational Seed + Runtime Evidence Report

P4 Version = 1.4
Pet Clinic Attempt 7 Performed = NO
Pet Clinic Required Seed Relations Unresolved = 0
Pet Clinic Seed Schema Validation = PASS
Runtime Evidence Operations Are Executable = YES
Journal PASS With Nested NOT_VERIFIED Allowed = NO
Generated/Synthetic Demo Images: 0
MANUAL_BYPASS = 0
Giant bespoke implementation prompt fallback count = 0

## Scope

Work was limited to `/Users/liuchenghan/Desktop/canonical-business-template`.

This pass hardened the canonical P4 executor after the V1.3 pet-clinic Attempt 6 failure where `customer_requirements_reservation_detail` had a required `reservation_id bigint not null` column but the generated seed omitted `reservation_id`.

No manual repair was performed in `/Users/liuchenghan/Desktop/pet-clinic-canonical-materialization-v1`.

No pet-clinic Attempt 7 real execution was performed.

## Root Cause Addressed

The V1.3 materializer generated schema and seed rows independently. Domain extension schema generation correctly created required parent relation columns, but demo seed generation did not derive required relation values from the same relational plan. This allowed a static-valid-looking materialization to reach Docker/MySQL and fail at Flyway seed execution.

V1.4 introduces a seed manifest and schema-to-seed validation so required relation columns and required business columns are checked before Docker runtime.

## Changes

- Executor version updated to `1.4`.
- Domain-extension seeds now include required parent relation columns such as `reservation_id`.
- Owned supporting entity seeds now include `owner_id`.
- Assigned supporting entity seeds now include `assignee_id`.
- Required business fields are seeded even when they are not among the first optional demo fields.
- `seed-manifest.yaml` is written for P4 runs.
- Execution result and runtime evidence now include seed dependency metrics.
- Runtime evidence operations now execute real build/Docker/health/smoke commands in non-dry-run mode.
- Runtime journal statuses now include controlled `SKIPPED_DEPENDENCY` and `ENVIRONMENT_BLOCKED`.
- Dependency-skipped runtime operations are counted separately from runtime failures.
- `PASS` with nested `NOT_VERIFIED` is rejected by controlled status validation.
- Workflow validator and execution-result schema were updated for V1.4 seed/runtime metrics.
- Executor README updated from V1.3 behavior to V1.4 behavior.

## Pet Clinic V1.4 Dry-Run Evidence

Dry-run artifact directory:

`requirement-workflow/runs/pet-clinic-materialization-v1/p4-v1.4-dry-run-20260825`

Observed dry-run result:

- `executorVersion: 1.4`
- `status: PASS`
- `dryRun: true`
- `nextPhaseAllowed: null`
- `seedDependencyFailures: 0`
- `requiredSeedRelations: 6`
- `resolvedSeedRelations: 6`
- `seedValidationPassed: true`
- `runtimeOperationsPlanned: 8`

The generated reservation-detail seed preview is:

```sql
insert into customer_requirements_reservation_detail (id, reservation_id, typed_customer_domain_attributes) values (1001, 1, 'demo-typed_customer_domain_attributes');
```

This directly fixes the Attempt 6 failure class: the required `reservation_id` is now present and resolved to the canonical parent seed reference.

## Runtime Evidence Behavior

V1.4 runtime operations are executable operations, not placeholder journal claims:

- `BUILD_BACKEND`: `mvn package`
- `BUILD_FRONTEND`: `npm ci` when lockfile exists, then `npm run build`
- `BUILD_DOCKER`: `docker compose build`
- `RUNTIME_DB_MIGRATION_VERIFY`: Docker compose runtime startup and backend log migration check
- `DATABASE_HEALTH_VERIFY`: compose service health polling
- `BACKEND_HEALTH_VERIFY`: backend actuator health polling
- `FRONTEND_REACHABILITY_VERIFY`: frontend HTTP reachability polling
- `MINIMAL_RUNTIME_SMOKE`: backend and frontend smoke checks

If a required runtime dependency fails, downstream runtime operations are journaled as `SKIPPED_DEPENDENCY`.

If Docker or another local runtime dependency is unavailable, the operation is journaled as `ENVIRONMENT_BLOCKED`.

## Verification

Passed:

- `python3 -m py_compile requirement-workflow/executor/conversion_executor.py requirement-workflow/tools/validate_workflow_artifacts.py requirement-workflow/executor/tests/test_conversion_executor.py requirement-workflow/tests/test_validate_workflow_artifacts.py`
- `python3 -m unittest requirement-workflow/executor/tests/test_conversion_executor.py requirement-workflow/tests/test_prepare_customer_delivery.py requirement-workflow/tests/test_validate_workflow_artifacts.py`
  - 162 tests passed.
  - Includes 30 new V1.4 executor regression tests plus validator status tests.
- Pet-clinic V1.4 dry-run only, no Attempt 7.
- `python3 requirement-workflow/tools/validate_workflow_artifacts.py --repo /Users/liuchenghan/Desktop/canonical-business-template --p4-dir requirement-workflow/runs/pet-clinic-materialization-v1/p4-v1.4-dry-run-20260825`
- `mvn test`
- `mvn package`
- `npm run build`
- `VITE_APP_LOCALE=zh-CN npm run build`
- `python3 requirement-workflow/tools/localization_scan.py /Users/liuchenghan/Desktop/canonical-business-template --output reports/localization-scan.md`
- `python3 requirement-workflow/tools/demo_media_scan.py --manifest config/demo-media.yaml --root /Users/liuchenghan/Desktop/canonical-business-template`
- `python3 requirement-workflow/tools/validate_conversion.py --project /Users/liuchenghan/Desktop/canonical-business-template --output-dir reports/conversion-validator-v1`

Environment-blocked:

- `docker compose build`
  - Docker daemon was unavailable at `unix:///Users/liuchenghan/.docker/run/docker.sock`.
  - This is an environment blocker, not a framework pass.
  - V1.4 has explicit `ENVIRONMENT_BLOCKED` runtime status handling for this case.

## Acceptance

The relational seed defect is fixed at the framework level. The pet-clinic dry-run preview now generates a schema-consistent reservation-detail seed with `reservation_id`, and static validation rejects missing required seed relation columns before Docker.

Runtime evidence hardening is implemented at the framework level. Runtime operations are executable, dependency skips and environment blockers have controlled statuses, and the validator no longer permits nested `NOT_VERIFIED` under a passing journal state.
