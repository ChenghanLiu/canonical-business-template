# Canonical Workflow V2 Stage 4 Final Rerun Report

## Summary
The fresh V2 rerun passed Semantic Blueprint, adapter artifact generation, P4 materialization, P5 validation, and evidence-backed desktop+mobile P6 browser QA with zero responsive and zero customer-copy findings. No P7 repair round was required. P8 was invoked and failed at delivery/archive creation because delivery sanitizer/archive gates remained unresolved outside the two targeted Stage 4 quality defect families.

## Exact Required Lines
Stage 4 Final Rerun = YES
Fresh Raw Requirements Used = YES
Fresh Customer Target Used = YES
Framework Changes During Final Rerun = 0
Manual Customer Functional Patches During Final Rerun = 0
Max Repair Rounds = 2
Third Repair Round Executed = NO
Initial Responsive Findings = 0
Final Responsive Findings = 0
Initial Customer-Copy Findings = 0
Final Customer-Copy Findings = 0
Final P5 Status = PASS
Final P6 Status = PASS
Final P6 Findings = 0
P8 Invoked = YES
P8 Overall Status = FAIL
Delivery Archive Created = NO
Final Workflow Status = FAILED

## Phase Evidence
- Semantic Blueprint V1: PASS.
- P4 materialization: PASS -> P5.
- P5 validation: PASS, checksRun=15, findings=0.
- P6 browser QA: PASS, checksRun=16, findings=0, browser pages=18 (9 desktop, 9 mobile at 390x844).
- P7: NOT_RUN_NO_REPAIR_REQUIRED.
- P8 delivery: FAIL; backend tests/package/frontend build/Docker/customer smoke all PASS; archiveCreated=false.

## P8 Blocker
- Sanitizer status: FAIL (effectiveStatus=PASS).
- Prohibited internal artifacts remaining: 1.
- Sanitizer finding codes: DELIVERY_CANONICAL_TERMINOLOGY_LEAK, DELIVERY_RUNTIME_DEPENDENCY_MISSING, DELIVERY_SECRET_FILE_PRESENT.
- Internal string findings: [{"path": "backend/src/main/resources/db/migration/V93__customer_role_identity.sql", "term": "Canonical Conversion"}].

## Harness Note
- A mistaken legacy orchestrator attempt was archived at `canonical-workflow-v2-stage4-final-rerun-legacy-harness-failed-20260829-003850` before the real V2 rerun was rebuilt in the required final rerun path. It did not invoke P4/P5/P6/P7/P8 and is not counted as the final rerun.
- The first direct P6 call was blocked by missing browser evidence. Fresh desktop+mobile P6 browser evidence was then collected and supplied; the evidence-backed P6 run passed.

CANONICAL WORKFLOW V2 STAGE 4 FINAL RERUN FAILED
