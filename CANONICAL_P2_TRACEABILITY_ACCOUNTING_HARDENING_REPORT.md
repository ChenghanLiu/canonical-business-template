# Canonical P2 Traceability Accounting Hardening Report

Hardening Type = BOUNDED_P2_AND_TRACEABILITY_ACCOUNTING
Equipment-Rental-Specific Mapping Rules Added = 0
Pet-Clinic-Specific Mapping Rules Added = 0
Required Atomic Requirements Deleted = 0
Required Atomic Requirements Downgraded To Optional = 0
Direct Mapping State Implemented = YES
Parent Accounting State Implemented = YES
Cross-Cutting Passthrough State Implemented = YES
Required Child IDs Preserved Into P3 = YES
P2 Consumes Requirement Hierarchy = PARTIAL
Unsafe Ambiguous Parent Assignment Allowed = NO
Required UNMAPPED Can Coexist With Clean P2 PASS = NO
Required BLOCKED Can Coexist With Clean P2 PASS = NO
Product Language Requires Fake Capability Mapping = NO
Non-Production Policy Requires Fake Capability Mapping = NO
Domain-Specific Executable Mapping Rules Added = 0
Synthetic Large Atomic Requirement Accounting = PASS
Pet-Clinic Bounded Compatibility = PASS
V3 169-Item Replay Executed = YES
V3 Full Benchmark Rerun = NO
P3 Or Later Full Pipeline Executed = NO
Customer Functional Source Changes = 0
V3 Replay Original Unmapped = 169
V3 Replay Directly Mapped = 43
V3 Replay Accounted By Parent = 66
V3 Replay Cross-Cutting Passthrough = 1
V3 Replay Blocked = 0
V3 Replay Unmapped = 59
V3 Replay Not Applicable = 0
V3 Replay Accounting Preserves All 169 Requirement IDs = YES

## Summary

V3 truthfully stopped at P2 because 169 required trace rows were unmapped. This hardening keeps that safety property while separating requirement identity from direct capability mapping. P2 now has explicit accounted states for direct mappings, source-hierarchy parent accounting, and cross-cutting passthrough. Required UNMAPPED/BLOCKED rows still prevent clean P2 PASS.
The V3 bounded replay is intentionally not a full benchmark rerun. It replays the same P1/P2 artifacts through the hardened accounting helper and leaves 59 rows unmapped, so V4 must restart from raw requirements to test end-to-end behavior.

## V3 Replay

| State | Count |
| --- | ---: |
| DIRECTLY_MAPPED | 43 |
| ACCOUNTED_BY_PARENT_MAPPING | 66 |
| CROSS_CUTTING_PASSTHROUGH | 1 |
| BLOCKED | 0 |
| UNMAPPED | 59 |
| NOT_APPLICABLE | 0 |

## Safety

- No required atomic requirements were deleted or downgraded to optional.
- Parent accounting requires source hierarchy/current parent evidence and preserves `parentRequirementId`, `mappingId`, and child `requirementId` into P3 obligations.
- Cross-cutting passthrough handles product language and demo/non-production policy without fake capability mappings.
- Stale direct/accounted trace cannot mask a deleted mapping in validators.

## Synthetic Scalability

A synthetic module with 20 fields, 10 statuses/details, and 5 actions used 1 explicit mapping row and preserved 35 downstream obligations. Result: PASS.

## Pet-Clinic Compatibility

{"status": "PASS", "mappingStatus": "PASS", "explicitRoleCoverage": 1.0, "blockingEscapeCount": 0, "moduleMappingConflictCount": 0}

## Tests

- python3 requirement-workflow/tools/tests/test_traceability_contract.py: PASS, 5 tests
- python3 requirement-workflow/mapper/tests/test_canonical_mapper.py: PASS, 56 tests
- python3 requirement-workflow/planner/tests/test_product_planner.py: PASS, 51 tests
- python3 requirement-workflow/tests/test_validate_workflow_artifacts.py: PASS, 12 tests
- python3 requirement-workflow/orchestrator/tests/test_workflow_orchestrator.py: PASS, 14 tests
- python3 -m py_compile affected modules: PASS

## Files Changed

- `requirement-workflow/tools/traceability_contract.py`
- `requirement-workflow/mapper/models.py`
- `requirement-workflow/mapper/mapping_validator.py`
- `requirement-workflow/planner/models.py`
- `requirement-workflow/tools/validate_workflow_artifacts.py`
- `requirement-workflow/mapper/README.md`
- `CANONICAL_REQUIREMENT_TRACEABILITY_CONTRACT_V1_REPORT.md`
- `requirement-workflow/tools/tests/test_traceability_contract.py`
- `requirement-workflow/planner/tests/test_product_planner.py`
- `requirement-workflow/compiler/tests/test_requirement_compiler.py`

## Next Step

RESTART_CN_EQUIPMENT_RENTAL_GENERALIZATION_V4_FROM_RAW_REQUIREMENTS
