# Canonical Conversion Executor V1.7

P4 consumes validated `customer-build-spec.yaml` plus P1/P2/P3 artifacts and creates a new customer project from the Canonical Template source.

It is intentionally only P4. It does not run formal P5/P6/P7 validation, autofix, final orchestration, or customer acceptance.

## Safety

- `--output` is required.
- Output cannot equal the canonical source.
- Output cannot be inside source runtime directories such as `backend/`, `frontend/`, `canonical-modules/`, or `requirement-workflow/`.
- Existing non-empty output directories are rejected.
- The executor hashes the source tree before and after execution and fails with `EXECUTION_SOURCE_MUTATED` if the source changes.
- Dry-run writes the P4 plan/result preview to `--run-dir` and does not create the customer project.

## Usage

```bash
python3 requirement-workflow/executor/conversion_executor.py \
  --source /path/to/canonical-business-template \
  --output /path/to/new-customer-project \
  --build-spec /path/to/p3/customer-build-spec.yaml \
  --product-plan /path/to/p3/product-plan.yaml \
  --modules /path/to/p2/module-selection.yaml \
  --role-matrix /path/to/p2/role-capability-matrix.yaml \
  --extensions /path/to/p2/domain-extension-plan.yaml \
  --p1-result /path/to/p1/requirement-result.yaml \
  --mapping-result /path/to/p2/mapping-result.yaml \
  --planning-result /path/to/p3/planning-result.yaml \
  --media-provider-mode REAL \
  --run-dir /path/to/run/p4
```

Fixture tests may use `--media-provider-mode FIXTURE --media-fixture-dir ...`.

## Outputs

- `execution-plan.yaml`
- `execution-journal.yaml`
- `execution-result.yaml`
- `seed-manifest.yaml`
- `role-materialization-evidence.yaml`
- `runtime-policy-evidence.yaml`
- `runtime-evidence.yaml`
- `runtime-service-graph.yaml`
- customer project source tree at `--output`

Demo media acquisition is behind a provider boundary. `REAL` mode uses validated real bitmap assets and does not require `--media-fixture-dir`; `FIXTURE` mode is reserved for tests/offline regressions. Generated/synthetic images are forbidden and recorded as `0`.

## V1.5 Runtime Service Graph And Semantic Parent Seeds

V1.5 keeps the V1.4 runtime dialect/deployment gates and adds an explicit Docker runtime service graph plus semantic parent seed resolution. Approved `CUSTOMER_SUPPORTING_ENTITY` and `DOMAIN_EXTENSION` concepts are converted into a materialization IR with explicit concept identity, deterministic unique technical names, runtime namespaces, central migration assignments, intended target paths, runtime database dialect metadata, a runtime service graph, and a seed manifest.

The runtime service graph records each service with `serviceId`, `serviceType`, `composeServiceName`, `required`, `dependencies`, `startupMode`, `healthCheck`, `reachabilityCheck`, `startupTimeout`, `requiredForRuntimeVerified`, and `requiredForSmoke`. Service roles are derived from `docker-compose.yml` metadata and service configuration rather than customer-specific literals. For the Docker demo shape, the required closure is database -> backend -> frontend -> smoke when frontend reachability is planned; backend-only products do not require a frontend service.

The seed manifest records required relation columns, dependency references, resolved values, unresolved relation failures, and schema validation state. A populated FK value alone is not enough. Required parent relations are semantically resolved only when the parent concept/resource exists, persistence is verified, a parent seed/runtime row is guaranteed before the child seed, and the child reference is derived from that parent contract. Domain-extension seeds include the required parent relation column, such as `reservation_id`, only after the parent has a resolved seed contract; owned/assigned supporting entities include `owner_id` or `assignee_id` through canonical principal seed contracts. Static validation rejects required seed/schema mismatches before Docker with controlled failures such as `P4_SEED_SCHEMA_MISMATCH`, `P4_REQUIRED_SEED_RELATION_UNRESOLVED`, `P4_REQUIRED_PARENT_RUNTIME_NOT_MATERIALIZED`, and `P4_REQUIRED_PARENT_SEED_NOT_AVAILABLE`.

Runtime layer operations include:

- `MATERIALIZE_DB_SCHEMA`
- `MATERIALIZE_BACKEND_MODEL`
- `MATERIALIZE_REPOSITORY`
- `MATERIALIZE_SERVICE`
- `MATERIALIZE_AUTHORIZATION`
- `MATERIALIZE_ROLE_IDENTITY`
- `MATERIALIZE_API`
- `MATERIALIZE_FRONTEND_LIST`
- `MATERIALIZE_FRONTEND_DETAIL`
- `MATERIALIZE_FRONTEND_FORM`
- `MATERIALIZE_SELECTOR`
- `MATERIALIZE_MEDIA_BINDING`
- `MATERIALIZE_DEMO_SEED`
- `MATERIALIZE_TESTS`
- `INTEGRATE_PARENT_EXTENSION`

P4 dry-run writes `materialization-ir.yaml`, `seed-manifest.yaml`, `role-materialization-evidence.yaml`, path registry data, migration assignments, validation gates, and an expanded `execution-plan.yaml`. Dry-run reports `projectedMaterializationLevel`; real execution reports evidence-backed `materializationLevel`. If a runtime-required concept expands only to descriptors, P4 fails with `DESCRIPTOR_ONLY_MATERIALIZATION_PLAN`.

## V1.6 Role Identity And Auth Surface Materialization

V1.6 adds the invariant `EXPLICIT CUSTOMER ROLE MUST SURVIVE INTO RUNTIME`.

Roles approved in P2/P3 are no longer allowed to disappear into canonical persona presets such as `USER`, `STAFF`, or `ADMIN` unless an explicit role-equivalence contract exists. The executor builds a role materialization inventory with P1/P2 role IDs, display name, runtime role ID, capabilities, negative capabilities, data scope, landing archetype, demo account, surface groups, and authorization bindings.

For each explicit non-visitor role, `MATERIALIZE_ROLE_IDENTITY` writes:

- `config/role-materialization-evidence.yaml`
- a Flyway migration such as `backend/src/main/resources/db/migration/V37__customer_role_identity.sql`
- `frontend/src/config/generatedRolePolicy.ts`

The Flyway migration uses the maintained `roles`, `users`, `user_roles`, `permissions`, and `role_permissions` tables. It creates one deterministic demo account per required explicit role and assigns the generated runtime role plus mapped permissions through the existing RBAC model.

The generated frontend policy controls:

- auth entry policy, including `AUTH_FIRST` for P3 `LOGIN_FIRST`
- role-specific post-login landing routes
- customer demo account display on the login page

The template also classifies frontend auth failures as `BAD_CREDENTIALS`, `SESSION_EXPIRED`, `FORBIDDEN`, `NETWORK_ERROR`, or `UNKNOWN_AUTH_ERROR`; a fresh login 401 maps to localized bad-credential copy instead of session-expired copy.

V1.6 preflight/P5 gates reject:

- `P4_EXPLICIT_ROLE_MATERIALIZATION_INCOMPLETE`
- `P4_UNAPPROVED_RUNTIME_ROLE_COLLAPSE`
- `P4_REQUIRED_DEMO_ROLE_ACCOUNT_MISSING`
- `P4_ROLE_LANDING_NOT_MATERIALIZED`
- `P4_ROLE_LANDING_ACCESS_INVALID`
- `P4_AUTH_ENTRY_POLICY_NOT_MATERIALIZED`
- `P4_AUTH_ERROR_CLASSIFICATION_INVALID`

## V1.7 Runtime Policy Enforcement And Customer Identity

V1.7 adds the invariant `STATIC CONFIG PRESENT != RUNTIME MATERIALIZATION VERIFIED`.

Runtime-sensitive P4-owned policies now move through explicit evidence states: planned, generated, wired, and runtime verified. The executor writes `runtime-policy-evidence.yaml` and summary fields in `execution-result.yaml` for:

- `AUTH_ENTRY_POLICY`
- `BAD_CREDENTIALS_POLICY`
- `SESSION_EXPIRED_POLICY`
- `CUSTOMER_PRODUCT_IDENTITY`

For real Docker-backed execution, `TRUE_MATERIALIZER` and `nextPhaseAllowed=P5` require `runtimePolicyVerified=true` in addition to the existing semantic/runtime/build/role gates. Dry-run may report projected policy coverage, but it does not claim runtime verification.

V1.7 materializes approved customer identity from P3 `productIdentity` into the maintained frontend metadata path, including `frontend/src/appMeta.ts`, `frontend/index.html`, and localized app identity strings. If upstream P3 artifacts do not provide a product name, P4 fails with `UPSTREAM_P3_CUSTOMER_IDENTITY_CONTRACT_GAP` instead of inventing a brand.

V1.7 runtime policy failures are controlled:

- `P4_AUTH_ENTRY_RUNTIME_MISMATCH`
- `P4_BAD_CREDENTIALS_RUNTIME_MISMATCH`
- `P4_SESSION_EXPIRED_RUNTIME_MISMATCH`
- `P4_CUSTOMER_IDENTITY_NOT_MATERIALIZED`

## Runtime Database Dialect

The current Canonical runtime database dialect is `MYSQL` with MySQL 8.4 in Docker. The executor distinguishes:

- `runtimeDatabaseDialect`: the deployment database dialect used for generated customer migrations.
- `testDatabaseDialect`: the fast local/test database path, such as H2 when present.

H2 or local test success is useful evidence, but it is not MySQL runtime migration evidence. V1.4 only claims implemented runtime dialect support for `MYSQL`; unsupported dialects fail with `P4_RUNTIME_DIALECT_UNSUPPORTED`.

Generated SQL flows through a dialect adapter. For MySQL, identity primary keys render as `bigint auto_increment primary key`, timestamps use MySQL-compatible `current_timestamp` defaults, booleans and logical types are mapped by the adapter, indexes use MySQL-valid syntax, and reserved table/column names are normalized deterministically. The static migration validator rejects known-invalid MySQL patterns, including `generated by default as identity`.

## Integrity Gates

V1.5 preflight validates:

- unique concept identities and deterministic technical names
- accidental technical-name collisions (`P4_TECHNICAL_NAME_COLLISION`)
- intended target path collisions (`P4_WRITE_COLLISION`)
- centrally allocated unique Flyway versions (`P4_MIGRATION_VERSION_COLLISION`)
- supported runtime database dialect
- generated migration SQL matches the selected runtime dialect
- generated demo seed rows satisfy required relation/business columns
- required seed relations resolve semantically to planned, generated, canonical, or runtime-created parent/principal rows
- required Docker runtime service closure and service dependency order
- provider mode/readiness
- planned generated-code validation gates

V1.5 post-write validation verifies generated Java shape, generated Vue structure, generated JUnit tests with `@Test` and assertions, executable migration content, seed SQL content, media file type, runtime service startup/health evidence, and runtime evidence self-consistency. Failed real execution cannot report `TRUE_MATERIALIZER`.

## Deployment Evidence

Docker-backed customer projects require runtime evidence before they can be called true materializations. `execution-result.yaml` and `runtime-evidence.yaml` record:

- `backendBuildVerified`
- `frontendBuildVerified`
- `runtimeDatabaseMigrationVerified`
- `dockerBuildVerified`
- `databaseHealthy`
- `backendHealthy`
- `frontendReachable`
- `minimalRuntimeSmokeVerified`
- `runtimeVerified`
- `seedDependenciesPlanned`
- `seedDependenciesResolved`
- `seedDependencyFailures`
- `requiredSeedRelations`
- `resolvedSeedRelations`
- `seedValidationPassed`
- `authEntryPolicy`
- `authEntryMaterialized`
- `explicitRolesPlanned`
- `explicitRolesMaterialized`
- `explicitRuntimeRoleCoverage`
- `runtimeRoleCollapses`
- `unapprovedRuntimeRoleCollapseCount`
- `demoRolesRequired`
- `demoRolesWithWorkingAccounts`
- `demoRoleAccountCoverage`
- `rolesWithPlannedLanding`
- `rolesWithMaterializedLanding`
- `roleLandingMaterializationCoverage`
- `roleSurfacesPlanned`
- `roleSurfacesMaterialized`
- `roleSurfaceCoverage`
- `deadSurfacePlanCount`
- `runtimeOperationsPlanned`
- `runtimeOperationsPassed`
- `runtimeOperationsFailed`
- `runtimeOperationsSkippedDependency`
- `runtimeOperationsEnvironmentBlocked`
- `runtimeServicesPlanned`
- `runtimeServicesRequired`
- `runtimeServicesStarted`
- `runtimeServicesVerified`
- `runtimeServiceFailures`

`buildVerified` means backend and frontend build gates passed. It does not mean the generated app starts. `runtimeVerified` means the Docker/runtime evidence contract passed.

For Docker-based projects, `TRUE_MATERIALIZER` requires execution completion, required artifacts materialized, backend build, frontend build, runtime database migration verification, Docker build/run verification, database health, backend health, frontend reachability when planned, minimal smoke verification, semantic seed verification, and no blocking provider failure.

`nextPhaseAllowed: P5` is emitted only when:

- `status: PASS`
- `materializationLevel: TRUE_MATERIALIZER`
- `runtimeVerified: true`

Runtime evidence operations execute real commands when not in dry-run: backend package, frontend build, Docker compose build, `docker compose up -d --build` for the complete required service closure, database health, backend health, frontend reachability, and minimal smoke verification. Journal entries may use only controlled statuses. Dependency-blocked runtime operations report `SKIPPED_DEPENDENCY`; unavailable infrastructure reports `ENVIRONMENT_BLOCKED`. A journal entry may not report top-level `PASS` while nested details are `NOT_VERIFIED`.

The standard workflow validator validates the embedded P4 fields inside `execution-plan.yaml`, `execution-result.yaml`, and `execution-journal.yaml`. `runtime-service-graph.yaml` and `seed-manifest.yaml` are emitted as supporting P4 evidence files and are validated by executor preflight/tests rather than by standalone workflow schema mapping.

Environment blockers such as an unavailable Docker daemon are controlled failures, not framework passes and not `TRUE_MATERIALIZER`.

## Deterministic Patterns

The executor deterministically derives:

- stable unique technical names from approved concept identity
- logical type mappings for `STRING`, `TEXT`, `INTEGER`, `DECIMAL`, `BOOLEAN`, `DATE`, `DATETIME`, `ENUM`, and `ENTITY_REF`
- relational migrations with ownership/assignment indexes
- backend model, repository, service, authorization, and API files
- frontend list/detail/form/selector surfaces where required
- demo seed and materialization tests

Ownership patterns are explicit for `OWN`, `ASSIGNED`, `ALL`, and `SCOPED`. Backend authorization is a required layer for owned and assigned supporting entities.

## Bounded AI / Codex Provider Boundary

Conventional boilerplate is deterministic first. Non-trivial future implementation can be delegated through `CodeMaterializationProvider`, one bounded operation at a time.

Example bounded operation contract:

```yaml
operation: MATERIALIZE_SUPPORTING_ENTITY_BACKEND
concept: Vehicle
allowedPaths:
  - backend/src/main/java/customer/
  - backend/src/test/java/customer/
requiredBehavior:
  - owned Vehicle CRUD
  - backend ownership enforcement
  - reservation selector reference validation
validation:
  - mvn -q -Dtest=VehicleMaterializationTest test
forbidden:
  - editing canonical source
  - implementing the whole customer app in one operation
  - creating a parallel reservation lifecycle
```

Provider output must be structured file intent constrained to the target customer project. Any attempt to write outside the target fails with `CODEGEN_SCOPE_VIOLATION`.

## Materialization Metrics

`execution-result.yaml` now records:

- `supportingEntitiesPlanned`
- `supportingEntitiesMaterialized`
- `supportingEntityMaterializationCoverage`
- `domainExtensionsPlanned`
- `domainExtensionsMaterialized`
- `domainExtensionMaterializationCoverage`
- `runtimeFilesCreated`
- `runtimeFilesModified`
- `migrationsCreated`
- `backendArtifactsCreated`
- `frontendArtifactsCreated`
- `testsCreated`
- `testFilesCreated`
- `generatedTestCasesDiscovered`
- `generatedTestCasesExecuted`
- `generatedTestCasesPassed`
- `generatedTestCasesFailed`
- `ownershipRulesMaterialized`
- `apiSurfacesMaterialized`
- `frontendSurfacesMaterialized`
- `descriptorOnlyRuntimeConceptCount`
- `uniqueRuntimeConceptCount`
- `technicalNameCollisionCount`
- `writeCollisionCount`
- `migrationVersionCollisionCount`
- `runtimeFilesPlanned`
- `runtimeFilesWritten`
- `uniqueRuntimeFilesWritten`
- `runtimeFilesValidated`
- `executionCompleted`
- `validationCompleted`
- `buildVerified`
- `runtimeDatabaseDialect`
- `testDatabaseDialect`
- `backendBuildVerified`
- `frontendBuildVerified`
- `runtimeDatabaseMigrationVerified`
- `dockerBuildVerified`
- `databaseHealthy`
- `backendHealthy`
- `frontendReachable`
- `minimalRuntimeSmokeVerified`
- `runtimeVerified`
- `materializationEvidenceComplete`
- `materializationLevel`
- `projectedMaterializationLevel`

`materializationLevel` is one of:

- `TRUE_MATERIALIZER`
- `PARTIAL_MATERIALIZER`
- `EXECUTION_FRAMEWORK_ONLY`

Real P4 PASS requires evidence-backed `TRUE_MATERIALIZER`, full supporting/entity coverage, full domain-extension coverage, source immutability, collision counts of `0`, no provider failure, `descriptorOnlyRuntimeConceptCount = 0`, and runtime verification when the customer project is Docker-backed.
