# Final Frozen Pet-Clinic End-to-End Acceptance Report

Run ID: `pet-clinic-final-p7-v1.14-acceptance`
Framework source: `/Users/liuchenghan/Desktop/canonical-business-template`
Fresh customer target: `/Users/liuchenghan/Desktop/pet-clinic-final-p7-v1.14`
Delivery target: `/Users/liuchenghan/Desktop/pet-clinic-final-p7-v1.14-delivery`
Raw requirements: `requirement-workflow/runs/pet-clinic-materialization-v1-raw-requirements.md`

## Verdict

Final Workflow Status = `REPAIR_REQUIRED`

The frozen workflow did not complete end to end. It stopped truthfully after exhausting the required `maxRepairRounds = 2`.

P8 Status = `NOT_RUN`

Reason: final P6 remained `REPAIR_REQUIRED` with 2 open accessibility findings after two bounded P7 rounds.

## Frozen Versions

- Orchestrator = `1.0`
- P1 = `1`
- P2 = `1.1`
- P3 = `1.1`
- P4 = `1.7`
- P5 = `1.1`
- P6 = `1.1`
- P7 = `1.14`
- P8 = `1.0`

Framework Changes During Acceptance = 0

Framework representative hash manifest:

- before: `/tmp/canonical-framework-before-v114-acceptance.sha256`
- after: `/tmp/canonical-framework-after-v114-acceptance.sha256`
- diff status: `0`
- manifest hash: `8d0f9452a569cd8d5f7e376fd2de69b0255452f0f7619c89e2b9bd927a5be108`

## Phase Results

| Phase | Status | Notes |
| --- | --- | --- |
| P1 | PASS | Requirement Compiler V1 |
| P2 | PASS | Canonical Mapper V1.1 |
| P3 | PASS | Product Planner V1.1 |
| P4 | PASS | Conversion Executor V1.7 |
| P5 round 0 | PASS | 0 findings |
| P6 round 0 | REPAIR_REQUIRED | 3 findings |
| P7 round 1 | PARTIAL | 1 kept, 2 rolled back ineffective |
| P5 round 1 | PASS | 0 findings |
| P6 round 1 | REPAIR_REQUIRED | 2 findings |
| P7 round 2 | PARTIAL | 0 kept, 2 rolled back ineffective |
| P5 round 2 | PASS | 0 findings |
| P6 round 2 | REPAIR_REQUIRED | 2 findings |
| P8 | NOT_RUN | Not delivery-eligible because final P6 did not pass |

## P4 Gates

- materializationLevel = `TRUE_MATERIALIZER`
- semanticMaterializationVerified = `true`
- runtimeVerified = `true`
- runtimePolicyVerified = `true`
- materializationEvidenceComplete = `true`
- backendBuildVerified = `true`
- frontendBuildVerified = `true`

## Browser Samples

P6 collected 6 pages in each browser evidence pass:

- round 0: 6 pages, 0 failure-like browser evidence records
- round 1: 6 pages, 0 failure-like browser evidence records
- round 2: 6 pages, 0 failure-like browser evidence records

## Initial P6 Findings

| Finding | Fingerprint | Logical Element | Scope | Class | Component Hint | Source Hint |
| --- | --- | --- | --- | --- | --- | --- |
| P6-ACCESSIBILITY-BASIC-854982B3 | 854982b3e71a2c55 | ACCOUNT_PET_UPLOAD_INPUT | CUSTOMER_CODE | LAYOUT_REPAIR | AccountCenterView.vue | AccountCenterView.vue |
| P6-ACCESSIBILITY-BASIC-2B803402 | 2b803402fdbc0e4f | RESOURCES_SEARCH_TEXT_INPUT | CUSTOMER_CODE | LAYOUT_REPAIR | FilterBar.vue | FilterBar.vue |
| P6-ACCESSIBILITY-BASIC-E6F8A542 | e6f8a542ba85b34a | RESOURCES_FILTER_SELECT_INPUT | CUSTOMER_CODE | LAYOUT_REPAIR | FilterBar.vue | FilterBar.vue |

## Final P6 Findings

| Finding | Fingerprint | Logical Element | Scope | Class | Component Hint | Source Hint | Actual |
| --- | --- | --- | --- | --- | --- | --- | --- |
| P6-ACCESSIBILITY-BASIC-73F53455 | 73f5345575129ca3 | RESOURCES_SEARCH_TEXT_INPUT | CUSTOMER_CODE | LAYOUT_REPAIR | FilterBar.vue | FilterBar.vue | `el-input__inner` had no accessible name |
| P6-ACCESSIBILITY-BASIC-A171BEA5 | a171bea585c07be5 | RESOURCES_FILTER_SELECT_INPUT | CUSTOMER_CODE | LAYOUT_REPAIR | FilterBar.vue | FilterBar.vue | `el-select__input` had no accessible name |

ACCOUNT_PET_UPLOAD_INPUT Final Status = RESOLVED

RESOURCES_SEARCH_TEXT_INPUT Final Status = STILL_OPEN

RESOURCES_FILTER_SELECT_INPUT Final Status = STILL_OPEN

## P7 Round 1

- status = `PARTIAL`
- groups received = 3
- groups kept = 1
- groups rolled back ineffective = 2
- customer files changed = 1
- frameworkChangesByP7 = 0
- upstreamArtifactChangesByP7 = 0
- manualBypassCount = 0
- giantFallbackCount = 0
- runtimeFreshnessPassed = 3
- runtimeFreshnessFailed = 0
- liveBrowserSampleCollectorInvocations = 5
- liveBrowserSampleCollectorSuccesses = 5
- liveBrowserSampleCollectorFailures = 0
- freshValidatorReplayPassed = 1
- validatorChecksPassed = 1
- validatorChecksFailed = 2
- finalTransactionConsistency = `CONSISTENT`

Round 1 outcomes:

- `P6-RG-001`: `KEPT_PENDING_FULL_REVALIDATION`
- `P6-RG-002`: `ROLLED_BACK_INEFFECTIVE`
- `P6-RG-003`: `ROLLED_BACK_INEFFECTIVE`

## P7 Round 2

- status = `PARTIAL`
- groups received = 2
- groups kept = 0
- groups rolled back ineffective = 2
- customer files changed = 0
- frameworkChangesByP7 = 0
- upstreamArtifactChangesByP7 = 0
- manualBypassCount = 0
- giantFallbackCount = 0
- runtimeFreshnessPassed = 2
- runtimeFreshnessFailed = 0
- liveBrowserSampleCollectorInvocations = 4
- liveBrowserSampleCollectorSuccesses = 4
- liveBrowserSampleCollectorFailures = 0
- freshValidatorReplayPassed = 0
- validatorChecksPassed = 0
- validatorChecksFailed = 2
- finalTransactionConsistency = `CONSISTENT`

Round 2 outcomes:

- `P6-RG-001`: `ROLLED_BACK_INEFFECTIVE`
- `P6-RG-002`: `ROLLED_BACK_INEFFECTIVE`

## Deployment / Runtime Evidence

Frontend Deployment Build Mode = `DOCKER_INTERNAL_BUILD`

Host Dist Used As Deployed Artifact Authority = NO

Evidence:

- frontend Dockerfile builds `dist` inside Docker using `RUN npm run build`
- nginx runtime stage copies `/workspace/dist` to `/usr/share/nginx/html`
- compose frontend build context is `./frontend`
- `frontend/.dockerignore` excludes `dist/`
- runtime freshness used Docker build input identity, image identity, container filesystem identity, HTTP-served identity, and browser-loaded asset identity

Permanent Docker --no-cache Used = NO

Random Timestamp Cache Busting Used = NO

## V1.14 Running Image Observer

Running Image Observations = 82

Running Image Observations Successful = 82

Running Image Observation Failures = 0

Running Image Genuine Mismatches = 0

Running Image Identity Observation Status = `OBSERVED`

V1.14 observer material improvement = YES

Evidence:

- all P7 round 1 image identity blocks had `runningImageObservationStatus = OBSERVED`
- all P7 round 2 image identity blocks had `runningImageObservationStatus = OBSERVED`
- no observed identity was empty
- no `RUNNING_IMAGE_MISMATCH` was produced
- every final P7 transaction consistency was `CONSISTENT`

## Keep / Rollback Gates

Functional Source Patch Alone Authorized KEEP = 0

Local Host Build Alone Authorized KEEP = 0

Unverified Running Image Authorized KEEP = 0

Stale Runtime Evidence Authorized KEEP = 0

Source-Only Rollbacks = 0 observed

Rollback Considered Complete Before Runtime Restoration = 0 observed

Committed Repairs Lost By Later Rollback = 0 observed

Rejected Repairs Remaining In Runtime = 0 observed

Retries Started From Drifted Runtime State = 0 observed

Functionally Identical Failed Retries Accepted = 0 observed

## Material Improvement Classification

Running Image Observer Material Improvement = YES

Transaction Verification Material Improvement = YES

End-to-End Material Improvement = PARTIAL

V1.14 removed the V1.13 false running-image failure mode and preserved transaction consistency through both repair rounds. The workflow still did not converge because the two resource accessibility repairs remained ineffective under fresh P6 evidence and were correctly rolled back.

## Final Result

Final P5 = PASS

Final P6 = REPAIR_REQUIRED

P8 = NOT_RUN

Final Workflow Status = REPAIR_REQUIRED

