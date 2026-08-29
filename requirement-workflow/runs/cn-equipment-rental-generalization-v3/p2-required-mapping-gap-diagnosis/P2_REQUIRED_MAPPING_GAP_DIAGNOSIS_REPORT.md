# P2 Required Mapping Gap Diagnosis Report

Diagnostic Mode = READ_ONLY
Benchmark = cn-equipment-rental-generalization-v3
P1 Required Requirements = 319
P2 Required Requirements Directly Mapped = 150
P2 Required Requirements Unmapped = 169
P2 Modified = NO
Traceability Contract Modified = NO
P3 Or Later Phases Executed = NO
Additional Benchmark Runs Executed = 0
Framework Changes During Diagnosis = 0
P2 Mapping Contract Level = MIXED
P1 Requirement Hierarchy Available = PARTIAL
P2 Consumes Requirement Hierarchy = NO
Atomic Requirements Dominate Unmapped Set = NO
High-Level Core Modules Unmapped = 9
Likely Aggregation/Accounting Gap Count = 81
Likely True Mapping Capability Gap Count = 36
Likely Cross-Cutting Passthrough Gap Count = 1
Ambiguous Requirement Count = 51
Inconclusive Requirement Count = 0
Classified Unmapped Count Sum = 169
Maintenance Parent Capability Mapped = NO
Maintenance Child Requirements Independently Unmapped = YES
Product Language Requires Direct Capability Mapping = NO
Traceability P2 Gate Assessment = TRACEABILITY_P2_GATE_UNDERSPECIFIED
Future 1000 Atomic Requirements Should Produce 1000 Independent Capability Mappings = NO
Primary Root Cause = MULTIPLE_ROOT_CAUSES
Architectural Owner = MULTIPLE
Recommended Next Action = D
Confidence = HIGH

## Executive Diagnosis

The 169-row failure is not one simple defect. P2 has real cross-domain capability gaps for high-level equipment-rental obligations, and the current traceability/accounting model also treats flattened atomic child requirements as independently blocking unless they happen to appear in P2 text/token evidence. P1 preserves stable flat requirement IDs but does not provide explicit parent/child hierarchy for P2 to consume.
The current P2 contract is mixed: it creates capability/module/workflow/role mappings, but Traceability Contract V1 evaluates each flat required requirement row independently as MAPPED or UNMAPPED. There is no explicit ACCOUNTED_BY_PARENT_MAPPING or CROSS_CUTTING_PASSTHROUGH state.

## Distribution

| Granularity Class | Mapped Count | Unmapped Count | Mapped Rate |
| --- | ---: | ---: | ---: |
| DOMAIN_MODULE | 0 | 5 | 0.00% |
| ROLE | 1 | 0 | 100.00% |
| ROLE_CAPABILITY | 14 | 31 | 31.11% |
| STATE_MODEL | 4 | 0 | 100.00% |
| STATUS_VALUE | 18 | 22 | 45.00% |
| DATA_ENTITY | 7 | 2 | 77.78% |
| DATA_FIELD | 14 | 44 | 24.14% |
| FILTER_SEARCH_CONTROL | 1 | 1 | 50.00% |
| UI_CONTENT | 3 | 0 | 100.00% |
| PRODUCT_LANGUAGE | 2 | 1 | 66.67% |
| DEMO_DATA | 7 | 0 | 100.00% |
| NAVIGATION | 0 | 10 | 0.00% |
| NON_PRODUCTION_POLICY | 2 | 0 | 100.00% |
| DISPLAY_REQUIREMENT | 0 | 2 | 0.00% |
| OTHER | 77 | 51 | 60.16% |

## Unmapped Implementation Level

- HIGH_LEVEL_CAPABILITY: 6 (3.55%)
- LOW_LEVEL_ATOMIC_DETAIL: 68 (40.24%)
- MID_LEVEL_IMPLEMENTATION_OBLIGATION: 95 (56.21%)

## Failure Reasons

- Required requirement has no P2 mapping, role, module, or policy evidence.: 169 (100.0%)

## Core Business Requirement Gap

- Equipment: REQ-UNIT-0015-D4B6C0C4; - 工程设备库存
- Rental Application: REQ-UNIT-0017-85B6CF0B, REQ-UNIT-0058-2F176A8D; - 客户租赁申请
- Rental Order: REQ-UNIT-0018-1B86D98F, REQ-UNIT-0043-E8ACA830, REQ-UNIT-0059-4E82B62C, REQ-UNIT-0072-370D4C9C, REQ-UNIT-0283-294957BC, REQ-UNIT-0354-6339DD97; - 租赁订单
- Return Workflow: REQ-UNIT-0019-BCCC4381; - 设备归还
- Maintenance: REQ-UNIT-0020-ED03066D; - 设备维修与保养
- Customer: REQ-UNIT-0021-2690672C; - 客户资料
- Dashboard: REQ-UNIT-0022-E0817308, REQ-UNIT-0351-2A87E021; - 运营概览
- Notification/Announcement: REQ-UNIT-0023-57C30758; - 通知与公告
- Role-Based Navigation: REQ-UNIT-0344-A9A992B6; - 设备中心
- Roles: none; REQ-UNIT-0033-BC1834D9 mapped, but P1 structured actors are ADMIN/CUSTOMER/OPERATOR only; 经理 is not preserved as its own actor.

## Maintenance Example

The top-level required maintenance module row REQ-UNIT-0020-ED03066D is UNMAPPED. The informational section header E. 维修与保养 is not blocking, and many maintenance actions/fields/statuses are also unmapped or only token-preserved. This is both a true capability mapping gap and an accounting gap for children.
Maintenance related rows inspected: 41

## Equipment Example

PARTIAL/FAIL: some equipment status/search/details rows are MAPPED by token/text evidence, but high-level 工程设备库存 and browse/create/edit capabilities are UNMAPPED.
NO: equipment has many atomic fields/statuses, but high-level equipment capabilities are also unmapped.

## Role Capability Example

PARTIAL: generic role requirement is mapped, but 经理 is not preserved as a structured actor and 运营员工 is shortened/collapsed to 运营/OPERATOR.
PARTIAL: some bullets are MAPPED by role-capability text, while many bullets under each role are UNMAPPED.

## Product Language And Policy

Product language is cross-cutting. The current P2 resolver correctly maps PRODUCT_LANGUAGE via metadata/policy passthrough, but the contract names it simply MAPPED rather than CROSS_CUTTING_PASSTHROUGH.
PARTIAL: explicit demo/no-real-payment policy rows are MAPPED as product/runtime policy metadata, but realistic Chinese demo content row REQ-UNIT-0407-C5BF0828 remains UNMAPPED.

## Mapped Quality Sample

- `REQ-UNIT-0310-3E3F8BCF` CORRECT: The final customer UI MUST be Chinese. — P2 evidence accounts for the requirement at the current contract level.
- `REQ-UNIT-0041-E6C30BFA` OVER_GENERIC: - 按类别/状态/关键字筛选设备 — Search/filter terms are preserved in P2 evidence, but independent search/filter control semantics are not strongly modeled.
- `REQ-UNIT-0033-BC1834D9` CORRECT: 至少支持以下角色： — P2 evidence accounts for the requirement at the current contract level.
- `REQ-UNIT-0025-C821160F` CORRECT: 这是一个演示型业务系统，不连接真实支付系统。 — P2 evidence accounts for the requirement at the current contract level.
- `REQ-UNIT-0197-6C984D5E` OVER_GENERIC: 客户可以从自己的租赁订单发起归还申请。 — Return request is preserved as role capability text, but P2 does not create a specific return workflow owner before the broader return module fails.
- `REQ-UNIT-0301-FC57FC94` CORRECT: - 租赁申请已批准 — P2 evidence accounts for the requirement at the current contract level.

## Architecture Options

- MODEL A - ATOMIC DIRECT MAPPING: safety=HIGH if complete; scalability=LOW; coupling=HIGH risk of domain-specific rule explosion; complexity=HIGH operational cost; silent-loss-risk=LOW but noisy false blocks
- MODEL B - HIERARCHICAL MAPPING: safety=HIGH if child IDs flow downstream; scalability=HIGH; coupling=LOW; complexity=MEDIUM; silent-loss-risk=MEDIUM unless audited child obligations are mandatory
- MODEL C - TYPE-SPECIFIC PIPELINES: safety=HIGH for language/policy/data details; scalability=HIGH; coupling=LOW; complexity=MEDIUM; silent-loss-risk=LOW if pass-through obligations are validated
- MODEL D - HYBRID: safety=HIGHEST; scalability=HIGH; coupling=LOW; complexity=MEDIUM_HIGH; silent-loss-risk=LOW with explicit accounting states

## Required Diagnostic Answers

- 1. What are the 169 requirements? See allUnmappedRequirements, complete 169-row inventory.
- 2. What percentage are atomic details? 40.24%
- 3. What percentage are high-level capabilities? 3.55%
- 4. What types map successfully today? ROLE, ROLE_CAPABILITY, STATE_MODEL, STATUS_VALUE, DATA_ENTITY, DATA_FIELD, FILTER_SEARCH_CONTROL, UI_CONTENT, PRODUCT_LANGUAGE, DEMO_DATA, NON_PRODUCTION_POLICY, OTHER
- 5. What types fail today? DOMAIN_MODULE, ROLE_CAPABILITY, STATUS_VALUE, DATA_ENTITY, DATA_FIELD, FILTER_SEARCH_CONTROL, PRODUCT_LANGUAGE, NAVIGATION, DISPLAY_REQUIREMENT, OTHER
- 6. Is Maintenance itself unmapped or only its children? Both: parent required maintenance row is unmapped and child details are independently unmapped.
- 7. Is Equipment itself unmapped or mainly its fields? Both: high-level equipment inventory/capabilities are unmapped; some fields/statuses also fail, but fields do not solely dominate.
- 8. Are role parents mapped? Partial: generic role rows map, but manager is not a structured actor.
- 9. Are role capability bullets mapped? Partial: mixed mapped/unmapped.
- 10. Is product language expected to map like a module? No; cross-cutting passthrough is more appropriate.
- 11. Should policies map like capabilities? No; policies should become constraints/guards/validation obligations.
- 12. Does P1 preserve hierarchy? Partial only via ordering/sections, not explicit parent IDs.
- 13. Does P2 use hierarchy? No.
- 14. Does Traceability Contract wrongly require direct P2 mapping for every atom? Effectively yes/underspecified.
- 15. Could parent accounting preserve child IDs safely? Yes, if downstream obligations keep child IDs.
- 16. Which requirements are genuine P2 capability gaps? See trueCapabilityGapAnalysis.genuineP2CapabilityGaps and highLevelUnmappedRequirements.
- 17. Which are accounting-model gaps? 81 likely aggregation/accounting cases; see JSON diagnosticGapClass.
- 18. Which are cross-cutting passthrough requirements? 1 likely cross-cutting cases; see crossCuttingAnalysis.
- 19. Would adding 169 new mapping rules be scalable? No.
- 20. What generic architecture works for a future 1,000-requirement system? Hybrid hierarchy plus type-specific passthrough with explicit accounting states and downstream child-ID obligations.
- 21. What smallest next hardening preserves traceability without forcing one capability mapping per field? Introduce bounded P2/traceability accounting states and require P3 obligations for every accounted child; do not add domain-specific mappings.
- 22. Does any proposed future solution introduce equipment-rental coupling? No, if based on generic hierarchy/type states rather than equipment-rental keywords.

## Recommendation

Recommended Next Action = D: BOUNDED_P2_AND_TRACEABILITY_ACCOUNTING_HARDENING. Do not add 169 equipment-rental mappings. Add generic accounting states and hierarchy/type passthrough semantics, while requiring every child requirement ID to become a downstream P3 obligation and later P4/P5/P6 evidence.
