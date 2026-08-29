# Canonical Requirement Traceability Contract V1 Report

Requirement Traceability Contract Version = 1
Current Additive Accounting Contract Version = 2
Hardening Type = BOUNDED_MULTI_PHASE_REQUIREMENT_COVERAGE
Equipment-Rental-Specific Framework Logic Added = NO
Pet-Clinic-Specific Framework Logic Added = NO
Raw Equipment-Rental Requirements Modified = NO
Customer Functional Source Changes During Hardening = 0
Full Equipment-Rental Benchmark Rerun = NO
P7 V1.16 Repair Semantics Modified = NO
Repair Attempt Budget Increased = NO
Stable Requirement Identity Implemented = YES
Required Requirement Can Silently Disappear Between Phases = NO
P1 Required Requirement Preservation Contract = IMPLEMENTED
P2 Required Requirement Mapping Coverage Contract = IMPLEMENTED
P3 Required Requirement Planning Coverage Contract = IMPLEMENTED
P4 Requirement-To-Materialization Coverage Contract = IMPLEMENTED
P5 Requirement-Aware Coverage Validation = IMPLEMENTED
P6 Required Runtime Context Coverage = IMPLEMENTED
P6 Required Product-Language Runtime Coverage = IMPLEMENTED
Failed Required P6 Context Can Disappear From PASS Denominator = NO
Required Product Language Is Hard-Coded To zh-CN = NO
Required Roles Are Hard-Coded To Equipment-Rental Roles = NO
Optional Missing Requirement Blocks Pipeline By Default = NO
P8 Pet-Clinic-Specific Smoke Credentials Remaining = 0
P8 Uses Current-Run Auth/Identity Evidence = YES
Missing Current-Run Required Smoke Identity Can Fall Back To Pet-Clinic Defaults = NO
Pet-Clinic Golden-Lineage Compatibility = INCONCLUSIVE
Equipment Rental V2 Coverage Replay Detects Module Gaps = YES
Equipment Rental V2 Coverage Replay Detects Product-Language Gap = YES
Equipment Rental V2 Coverage Replay Detects Required-Role Context Gap = YES
Equipment Rental V2 Coverage Replay Rejects Stale Pet-Clinic Credentials = YES
Full Cross-Domain Benchmark Performed = NO

## Artifacts

- `requirement-workflow/tools/traceability_contract.py`
- `requirement-workflow/tools/tests/test_traceability_contract.py`
- `requirement-workflow/runs/cn-equipment-rental-generalization-v2/requirement-traceability-contract-v1-hardening/requirement-traceability-contract-v1-hardening.json`
- `requirement-workflow/runs/cn-equipment-rental-generalization-v2/requirement-traceability-contract-v1-hardening/requirement-traceability-contract-v1-hardening.yaml`
- `requirement-workflow/runs/cn-equipment-rental-generalization-v2/requirement-traceability-contract-v1-hardening/equipment-rental-v2-coverage-replay.json`
- `requirement-workflow/runs/cn-equipment-rental-generalization-v2/requirement-traceability-contract-v1-hardening/equipment-rental-v2-coverage-replay.yaml`

## Phase Wiring

P1 now attaches stable raw requirement units to `customer-requirements.yaml` and writes `requirement-traceability.yaml`.

P2 advances the same denominator to MAPPED or an explicit blocking state. Required requirements without mapping, role, module, or policy evidence fail P2.

P2 now separates direct capability mapping from requirement accounting. A
required row may be `DIRECTLY_MAPPED`, `ACCOUNTED_BY_PARENT_MAPPING`,
`CROSS_CUTTING_PASSTHROUGH`, `UNMAPPED`, `BLOCKED`, or `NOT_APPLICABLE`.
Parent accounting is only valid when source hierarchy or equivalent grouping
evidence connects an atomic child to a mapped parent, and the child requirement
ID remains present for P3 obligations. Cross-cutting passthrough is used for
global requirements such as product language and demo/non-production policy
without inventing fake capability mappings.

P3 turns mapped required requirements into `implementationObligations` and writes `implementation-obligations.yaml`. Required requirements without concrete obligations fail P3.

P4 writes `requirement-coverage.yaml` and records requirement coverage in `execution-result.yaml`. Real execution blocks missing required materialization evidence; dry-run records coverage but does not claim P5 handoff.

P5 consumes P4 requirement coverage and blocks missing/failed required trace rows instead of counting only narrowed P1 capabilities.

P6 adds `P6-REQUIRED-CONTEXTS` and generic required-locale runtime mismatch detection. Required role capture failures now enter the PASS denominator.

P8 reads enabled current-run accounts from `frontend/src/config/generatedRolePolicy.ts` and fails closed if none exist. The delivery agent no longer contains hardcoded pet-clinic smoke usernames.

## Validation

- `python3 -m py_compile ...`: PASS for touched Python modules.
- `python3 requirement-workflow/tools/tests/test_traceability_contract.py`: PASS, 2 tests.
- Synthetic bounded P1→P4 dry-run: PASS through P1/P2/P3/P4, with requirement coverage emitted and no P5 handoff claimed for dry-run.
- `pytest`: NOT_RUN because local `/Library/Frameworks/Python.framework/Versions/3.6/bin/python3` has no `pytest` module.

## Replay

The equipment-rental V2 replay was read-only and used the existing false-pass diagnosis. It was not a full benchmark rerun.

The new contract detects the prior module gap via required requirement mapping/materialization denominator, detects the product-language gap through P3 language obligations and P6 runtime text mismatch, detects role context gaps through P6 current-run role evidence, and rejects stale pet-clinic smoke credentials in P8.

## Residual Risk

Pet-clinic golden-lineage compatibility is inconclusive because the task explicitly forbade a full cross-domain benchmark. Existing tests under `requirement-workflow/visual-validator/tests` still contain pet-clinic fixture data, which is test fixture content rather than active framework smoke defaults.
