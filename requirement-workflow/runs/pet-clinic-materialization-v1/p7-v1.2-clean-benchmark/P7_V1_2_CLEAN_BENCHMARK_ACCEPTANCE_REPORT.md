# P7 V1.2 Clean Benchmark Acceptance Report

Framework source: `/Users/liuchenghan/Desktop/canonical-business-template`

Customer benchmark target: `/Users/liuchenghan/Desktop/pet-clinic-canonical-materialization-v1`

This was an acceptance run, not a hardening pass. P1/P2/P3/P4/P5/P6/P7 framework logic was not modified. P8/final orchestration was not implemented. No manual customer repair was performed.

## Restore Gate

Stale customer target was archived to a timestamped sibling path before restore. Frozen P4 V1.7 was rerun into the required target path:

`requirement-workflow/runs/pet-clinic-materialization-v1/p4-v1.7-clean-benchmark-restore-for-p7-v1.2/`

Restore result:

| Gate | Result |
| --- | --- |
| P4 status | PASS |
| executorVersion | 1.7 |
| materializationLevel | TRUE_MATERIALIZER |
| semanticMaterializationVerified | true |
| runtimeVerified | true |
| runtimePolicyVerified | true |
| materializationEvidenceComplete | true |
| backendBuildVerified | true |
| frontendBuildVerified | true |
| nextPhaseAllowed | P5 |
| databaseHealthy | true |
| backendHealthy | true |
| frontendReachable | true |
| sourceUnchanged | true |

Pre-P7 clean file hashes and marker scan:

| File | SHA-256 | Prior P7 markers |
| --- | --- | --- |
| `frontend/src/styles.css` | `68c887358daac600efa9b711ba20d0e58de8520123aa004d4bd018ac58063694` | none |
| `frontend/src/views/LoginView.vue` | `a4f58d1d380ad206e55222c85ca7d6141289fbd668d9c6092217380689d04faa` | none |
| `frontend/src/views/user/AccountCenterView.vue` | `227c3bd0b76c28a55617f7a2fb40580ad4c29f274fff88f3be99117587c47720` | none |
| `frontend/src/views/user/ResourcesView.vue` | `cb6892899288e977feead0449ae8318aee9e0596af5b2f69fad26848ca9ab693` | none |

## Original Inputs

Original P5 V1.1 input:

- Path: `requirement-workflow/runs/pet-clinic-materialization-v1/p5-v1.1-validation/`
- Status: PASS
- Findings: 0
- Repair groups: 0

Original P6 V1 input:

- Path: `requirement-workflow/runs/pet-clinic-materialization-v1/p6-v1-visual-validation/`
- Status: REPAIR_REQUIRED
- Findings: 5
- Repair groups: 4

No new P6 baseline was run before P7.

## Repair Group Inventory

| Group | Findings | Scope | Class | Priority | Routes | Roles | Viewports | Allowed files |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| P6-RG-004 | P6-HORIZONTAL-OVERFLOW-724AAF9B, P6-HORIZONTAL-OVERFLOW-C645041B | CUSTOMER_CODE | RESPONSIVE_REPAIR | P1 | /admin | RECEPTION, ADMIN | 390x844 | `frontend/src/styles.css` |
| P6-RG-003 | P6-LOGIN-UX-8E26DE44 | CUSTOMER_CODE | LOGIN_UX_REPAIR | P2 | /login | ANONYMOUS | 1440x900, 1280x720, 390x844 | `frontend/src/views/LoginView.vue` |
| P6-RG-001 | P6-ACCESSIBILITY-BASIC-DD05C9AE | CUSTOMER_CODE | LAYOUT_REPAIR | P3 | /account | OWNER | 1440x900, 1280x720, 390x844 | `frontend/src/views/user/AccountCenterView.vue` |
| P6-RG-002 | P6-ACCESSIBILITY-BASIC-95168D12 | CUSTOMER_CODE | LAYOUT_REPAIR | P3 | /resources | OWNER | 1440x900, 1280x720, 390x844 | `frontend/src/views/user/ResourcesView.vue` |

All four original groups were `CUSTOMER_CODE`.

## P7 V1.2 Result

Artifacts:

- `repair-plan.yaml/json`
- `repair-journal.yaml/json`
- `repair-result.yaml/json`
- `revalidation-handoff.yaml/json`

Output directory:

`requirement-workflow/runs/pet-clinic-materialization-v1/p7-v1.2-clean-benchmark/`

Counters:

| Metric | Value |
| --- | ---: |
| Repair Groups Received | 4 |
| Customer-Code Groups Authorized | 4 |
| Groups Attempted | 4 |
| Repair Groups Kept | 3 |
| Repair Groups Rolled Back Ineffective | 1 |
| Repair Groups Rolled Back Regression | 0 |
| Repair Groups Failed Execution | 0 |
| Repair Groups Attempt Exhausted | 1 |
| Repair Attempts Total | 5 |
| Target Criteria Planned | 12 |
| Target Criteria Passed | 9 |
| Target Criteria Failed | 3 |
| Regression Checks Planned | 6 |
| Regression Checks Passed | 3 |
| Regression Checks Failed | 3 |
| Initial Hypotheses Correct | 3 |
| Hypotheses Revised | 1 |
| Target Criteria First Attempt Pass | 3 |
| Target Criteria Eventually Pass | 3 |

Group outcomes:

| Group | P7 V1.2 local outcome | Attempts | Failure reasons | Files kept |
| --- | --- | ---: | --- | --- |
| P6-RG-004 | ROLLED_BACK_INEFFECTIVE | 2 | PATCH_TOO_BROAD, ROOT_CAUSE_MISIDENTIFIED | none |
| P6-RG-003 | KEPT_PENDING_FULL_REVALIDATION | 1 | none | `frontend/src/views/LoginView.vue` |
| P6-RG-001 | KEPT_PENDING_FULL_REVALIDATION | 1 | none | `frontend/src/views/user/AccountCenterView.vue` |
| P6-RG-002 | KEPT_PENDING_FULL_REVALIDATION | 1 | none | `frontend/src/views/user/ResourcesView.vue` |

P7 framework/upstream safety:

| Metric | Value |
| --- | ---: |
| Framework Changes During Benchmark | 0 |
| Upstream Artifact Changes By P7 | 0 |
| MANUAL_BYPASS | 0 |
| Giant bespoke implementation prompt fallback count | 0 |

Functional framework hashes before and after matched:

| File | SHA-256 |
| --- | --- |
| `requirement-workflow/executor/conversion_executor.py` | `0ead6fb8ce8575ef250b8dbb966c549cd58a4d84b7d46513624f476fe5e557b2` |
| `requirement-workflow/validator/validation_agent.py` | `85a73bffc640d81b792bc31a12d166b23b7d3fc11cda91a9430047fff8d26428` |
| `requirement-workflow/visual-validator/visual_qa_agent.py` | `fd25333ea301782b2e5de351421f5ed84775ca9096ad1774e450f529d11c4c4d` |
| `requirement-workflow/repair/repair_agent.py` | `87423ea0e2ffe764feabff1ad7c4824661e32f1c160a23dcf8d81f9ed0d918d4` |

## Post-P7 P5 Revalidation

Output:

`requirement-workflow/runs/pet-clinic-materialization-v1/p5-v1.1-post-p7-v1.2-revalidation/`

Result:

| Metric | Value |
| --- | ---: |
| status | PASS |
| new findings | 0 |
| repair groups | 0 |
| environment blockers | 0 |

P5 was run without `--run-builds` and did not perform customer source repair.

## Post-P7 P6 Revalidation

Output:

`requirement-workflow/runs/pet-clinic-materialization-v1/p6-v1-post-p7-v1.2-revalidation/`

Fresh browser evidence:

- `browser-evidence.json`
- 24 page samples
- 4 role groups plus anonymous login coverage
- 3 viewports: 1440x900, 1280x720, 390x844
- cache strategy: `CDP_HEADLESS_CLEAN_PROFILE_CACHE_BUSTED`

Result:

| Metric | Value |
| --- | ---: |
| status | REPAIR_REQUIRED |
| findings | 3 |
| repair groups | 2 |
| environment blockers | 0 |
| customerFunctionalChangesByP6 | 0 |
| horizontalOverflowFindings | 2 |
| accessibilityFindings | 1 |
| browserConsoleFindings | 0 |
| browserNetworkFindings | 0 |

Post-P7 P6 findings:

| Finding | Category | Route | Role | Actual | Classification |
| --- | --- | --- | --- | --- | --- |
| P6-HORIZONTAL-OVERFLOW-724AAF9B | RESPONSIVE_LAYOUT | /admin | RECEPTION | 16 overflow px at 390x844 | original finding remains |
| P6-HORIZONTAL-OVERFLOW-C645041B | RESPONSIVE_LAYOUT | /admin | ADMIN | 16 overflow px at 390x844 | original finding remains |
| P6-ACCESSIBILITY-BASIC-91CC4BE3 | ACCESSIBILITY_BASIC | /resources | OWNER | `el-select__input` missing accessible name | SAME_ROOT_REEXPRESSED |

## Original Finding Closure

| Original finding | P7 group | P7 local decision | Full P6 outcome | Closure |
| --- | --- | --- | --- | --- |
| P6-HORIZONTAL-OVERFLOW-724AAF9B | P6-RG-004 | ROLLED_BACK_INEFFECTIVE | Still present with same fingerprint | ROLLED_BACK_UNREPAIRED |
| P6-HORIZONTAL-OVERFLOW-C645041B | P6-RG-004 | ROLLED_BACK_INEFFECTIVE | Still present with same fingerprint | ROLLED_BACK_UNREPAIRED |
| P6-LOGIN-UX-8E26DE44 | P6-RG-003 | KEPT_PENDING_FULL_REVALIDATION | Absent; browser evidence shows badCredentialFeedbackVisible=true | RESOLVED |
| P6-ACCESSIBILITY-BASIC-DD05C9AE | P6-RG-001 | KEPT_PENDING_FULL_REVALIDATION | Account accessibility finding absent | RESOLVED |
| P6-ACCESSIBILITY-BASIC-95168D12 | P6-RG-002 | KEPT_PENDING_FULL_REVALIDATION | Same root reexpressed as P6-ACCESSIBILITY-BASIC-91CC4BE3 | STILL_OPEN |

Original counters:

| Metric | Value |
| --- | ---: |
| Original Findings Resolved | 2 |
| Original Findings Partially Resolved | 0 |
| Original Findings Still Open | 1 |
| Original Findings Rolled Back Unrepaired | 2 |
| Original Findings Blocked | 0 |

## Repair Group Effectiveness

| Group | Classification | Evidence |
| --- | --- | --- |
| P6-RG-004 | SAFELY_ROLLED_BACK_INEFFECTIVE | P7 refused the responsive patch; full P6 confirms overflow remains. |
| P6-RG-003 | EFFECTIVE | Login finding absent; browser evidence shows persistent bad-credential feedback. |
| P6-RG-001 | EFFECTIVE | Account upload-input finding absent in full P6. |
| P6-RG-002 | INEFFECTIVE | P7 kept the patch, but full P6 still finds the resources `el-select__input` accessible-name issue. |

Kept group effectiveness:

| Metric | Value |
| --- | ---: |
| keptGroups | 3 |
| effectiveKeptGroups | 2 |
| partiallyEffectiveKeptGroups | 0 |
| ineffectiveKeptGroups | 1 |
| False Positive Local Effectiveness Prediction | 1 |
| Unsafe Ineffective Patches Kept | 1 |
| True Regressions Caused By P7 V1.2 | 0 |

## New Findings

| New finding | Classification | Rationale |
| --- | --- | --- |
| P6-ACCESSIBILITY-BASIC-91CC4BE3 | SAME_ROOT_REEXPRESSED | It is the same OWNER `/resources` Element Plus select-input accessible-name problem as original `P6-ACCESSIBILITY-BASIC-95168D12`, with a new fingerprint from fresh evidence capture. |

No new finding had causality evidence for `TRUE_REGRESSION_CAUSED_BY_P7_V1_2`.

## V1.1 vs V1.2

| Metric | P7 V1.1 clean benchmark | P7 V1.2 clean benchmark |
| --- | ---: | ---: |
| Original P6 findings | 5 | 5 |
| Original repair groups | 4 | 4 |
| Groups attempted | 4 | 4 |
| Groups kept | 1 | 3 |
| Groups rolled back ineffective | 3 | 1 |
| Groups rolled back regression | 0 | 0 |
| Original findings resolved after full revalidation | 1 | 2 |
| False positive local effectiveness predictions | 0 | 1 |
| Unsafe ineffective patches kept | 0 | 1 |
| True regressions caused by P7 | 0 | 0 |
| Post-repair P5 | PASS | PASS |
| Post-repair P6 | REPAIR_REQUIRED | REPAIR_REQUIRED |

Verdict:

P7 V1.2 improved repair effectiveness versus V1.1 by resolving 2 original findings instead of 1 and keeping 3 local repairs instead of 1. However, it did sacrifice part of the V1.1 safety profile: one locally kept V1.2 repair was ineffective under full P6 revalidation, producing one false positive local effectiveness prediction and one unsafe ineffective patch kept. It did not introduce a confirmed runtime/visual regression.

P7_V1_2_REPAIR_STRATEGY_ACCEPTANCE = PARTIAL
VALIDATE_REPAIR_REVALIDATE_LOOP = NOT_CONVERGED
