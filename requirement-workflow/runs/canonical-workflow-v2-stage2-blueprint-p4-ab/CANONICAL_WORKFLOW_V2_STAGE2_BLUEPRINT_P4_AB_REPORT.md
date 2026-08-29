# Canonical Workflow V2 Stage 2 Blueprint-P4 A/B Report

Stage = 2
Stage Name = BLUEPRINT_TO_P4_ISOLATED_AB_MATERIALIZATION
Same Raw Requirements Used = YES
Same P4 Implementation Used = YES
Same Template/Rule Repository Used = YES
Framework Changes During Experiment = 0
Manual Customer Functional Patches = 0
P5 Invoked = NO
P6 Full Validation Invoked = NO
P7 Invoked = NO
P8 Invoked = NO
Equipment Rental V4 Benchmark Executed = NO
Legacy P4 Eligibility = NO
Legacy P4 Status = NOT_RUN
Blueprint Validation = PASS
Blueprint P4 Eligibility = YES
Blueprint P4 Status = FAIL
Blueprint Semantic Capabilities = 42
Blueprint Atomic Details Orphaned = 0
Legacy Customer UI Language = NOT_EVALUABLE
Blueprint Customer UI Language = NOT_EVALUABLE
Legacy Maintenance Module = NOT_MATERIALIZED
Blueprint Maintenance Module = NOT_MATERIALIZED
Legacy Return Workflow = NOT_MATERIALIZED
Blueprint Return Workflow = NOT_MATERIALIZED
Legacy Role-Based Navigation = NOT_MATERIALIZED
Blueprint Role-Based Navigation = NOT_MATERIALIZED
Legacy Template Leakage = INCONCLUSIVE
Blueprint Template Leakage = INCONCLUSIVE
Domain-Specific Semantic Rules Added = 0
Stage 2 A/B Verdict = INCONCLUSIVE

## Summary

The Stage 2 experiment used the same raw Chinese equipment-rental requirements and the same current P4 materializer. Framework logic was frozen. No P5, P6, P7, P8, V4, or manual customer patching was performed.

Legacy path result: P1 passed, but current frozen P2 failed with required unmapped traceability rows, so P3 and P4 were not legally eligible. Legacy P4 was not fabricated.

Blueprint path result: Semantic Blueprint V1 passed validation with 42 semantic capabilities, 281 atomic details, and 0 orphan atomic details. The adapter emitted P4-compatible artifacts and P4 planned 945 runtime files, but current P4 rejected the adapter output before writing customer source.

## Blueprint P4 Failure

P4 status: `FAIL`

Blocking findings:

- `EXECUTION_UI_DNA_UNSUPPORTED`: Unsupported UI DNA preset: OPERATIONAL
- `P4_EXPLICIT_ROLE_MATERIALIZATION_INCOMPLETE`: Explicit customer runtime role coverage is incomplete.
- `P4_UNAPPROVED_RUNTIME_ROLE_COLLAPSE`: Customer runtime roles collapsed without an equivalence contract.


Build/runtime quality for Blueprint: backend build FAIL, frontend build FAIL, Docker verification FAIL, runtime verification FAIL because P4 failed before materialization. The target directory `/Users/liuchenghan/Desktop/cn-equipment-rental-stage2-blueprint` was not created.

## Adapter Loss Analysis

Loss occurred at Blueprint-to-P4 adapter / P4 input compatibility, not at raw Blueprint validation. Evidence:

- Blueprint validation PASS.
- Major sections covered: 42/42.
- Atomic details accounted: 281/281.
- Adapter status PASS and `atomicP2Emulation=false`.
- P4 rejected unsupported `OPERATIONAL` UI DNA and explicit role materialization collapsed 8 planned roles.
- P4 wrote 0 runtime files.

## Legacy Loss Analysis

Loss occurred at legacy P2. Evidence:

- P1 status: `PASS`.
- P1 required trace rows: 319.
- P2 status: `FAIL`.
- P2 accounted required rows: 222.
- P2 unmapped required rows: 97.
- P3/P4 were not legally reached.

## Common Customer-Quality Matrix

| Dimension | Raw Requirement | Legacy Result | Blueprint Result | Winner | Evidence |
| --- | --- | --- | --- | --- | --- |
| Product Language | zh-CN customer-facing product language | NOT_MATERIALIZED | NOT_MATERIALIZED | TIE | Legacy stopped at P2; Blueprint P4 wrote 0 runtime files. |
| Roles | 客户, 运营员工, 经理, 管理员 | NOT_MATERIALIZED | NOT_MATERIALIZED | TIE | Blueprint semantic roles exist but P4 role materialization failed; legacy no P4. |
| Equipment Module | equipment inventory/details/status/image | NOT_MATERIALIZED | NOT_MATERIALIZED | TIE | No customer source materialized in either path. |
| Rental Application | customer rental request submission and review | NOT_MATERIALIZED | NOT_MATERIALIZED | TIE | Blueprint contains source semantics; P4 failed before writing files. |
| Rental Order | approved applications form rental orders | NOT_MATERIALIZED | NOT_MATERIALIZED | TIE | No generated order model/page/source available. |
| Return Workflow | customer return request and operations handling | NOT_MATERIALIZED | NOT_MATERIALIZED | TIE | Blueprint contains return-like details; P4 did not materialize them. |
| Maintenance | maintenance entity, fields, statuses, actions, relationship | NOT_MATERIALIZED | NOT_MATERIALIZED | TIE | Blueprint contains maintenance-like details; P4 did not materialize them. |
| Customer Management | customer profile and management | NOT_MATERIALIZED | NOT_MATERIALIZED | TIE | No generated customer management source available. |
| Dashboard | manager/admin overview and metrics | NOT_MATERIALIZED | NOT_MATERIALIZED | TIE | Blueprint selected dashboard hints; no runtime files written. |
| Notification/Announcement | notifications and announcements | NOT_MATERIALIZED | NOT_MATERIALIZED | TIE | Blueprint source contains notification-like details; no P4 output. |
| Role-Based Navigation | role scoped navigation | NOT_MATERIALIZED | NOT_MATERIALIZED | TIE | Blueprint has navigation records; P4 role materialization failed. |
| Search/Filter UX | keyword/status/category filters | NOT_MATERIALIZED | NOT_MATERIALIZED | TIE | No generated UI available. |
| Chinese Demo Data | Chinese demo/showcase data | NOT_MATERIALIZED | NOT_MATERIALIZED | TIE | P4 failed before seed/demo materialization. |
| Demo/Non-Production Policy | demo-only payment/settlement policy | NOT_MATERIALIZED | NOT_MATERIALIZED | TIE | Blueprint cross-cutting preserved; no P4 runtime output. |

## Focused Comparisons

Maintenance: both paths are `NOT_MATERIALIZED`. Blueprint contains maintenance-like source semantics, but P4 wrote no source. Legacy did not reach P4.

Return workflow: both paths are `NOT_MATERIALIZED`. Blueprint contains return-like source semantics, but no generated customer source exists. Legacy did not reach P4.

Roles/navigation: both paths are `NOT_MATERIALIZED`. Blueprint planned 8 explicit roles, but P4 materialized 0 and reported 8 runtime role collapses.

Product language: both customer UIs are `NOT_EVALUABLE` because neither target was materialized. Blueprint semantic language was `zh-CN`.

Template leakage: `INCONCLUSIVE` for both because no customer UI/source was materialized.

## Compression Value

- Legacy atomic required count: 319
- Legacy P2 unmapped required count in this frozen run: 97
- Blueprint semantic capabilities: 42
- Blueprint atomic details: 281
- Blueprint orphan details: 0

This demonstrates compression and preservation, but does not by itself prove better customer materialization.

## Verdict

`INCONCLUSIVE`: Blueprint is semantically promising and reached P4 eligibility while legacy did not, but neither path produced a materialized customer system. The immediate blocker is adapter/P4 compatibility, not P5/P6/P7/P8.

## Stage 3 Recommendation

HARDEN_BLUEPRINT_TO_P4_ADAPTER_BEFORE_STAGE3
