# Canonical P7 Repair Agent V1.16 Target-Specific Verification Report

P7 Version = 1.16
P6 Version = 1.1
P6 Overall Accessibility Semantics Changed = NO
P6 Overall PASS/FAIL Semantics Changed = NO
P6 Finding Generation Semantics Changed = NO
Search Exact-DOM Repair Strategy Semantics Changed = NO
Select Exact-DOM Repair Strategy Semantics Changed = NO
Upload Repair Strategy Semantics Changed = NO
Docker Runtime Identity Semantics Changed = NO
Transaction Semantics Changed = NO
Running Image Observer Semantics Changed = NO
Customer Functional Source Changes During Hardening = 0
Target-Specific Verification Implemented = YES
Target Verification Reuses P6 Accessibility Semantics = YES
Overall Check FAIL Can Coexist With Repaired Target PASS = YES
Sibling Failure Can Force Successful Target Rollback = NO
Absence From missingControlNames Alone Authorizes PASS = NO
Exact Target Presence And Semantics Required For PASS = YES
Search PASS While Select Fails Fixture = PASS
Select PASS While Search Fails Fixture = PASS
Both Targets PASS Fixture = PASS
Target Missing Fixture = PASS
Target Ambiguous Fixture = PASS
Context Mismatch Fixture = PASS
Historical V1.15 Overall P6 Outcomes Rewritten = NO
Repair Attempt Budget Increased = NO
Third Repair Round Executed = NO
Full Orchestrated Acceptance Performed = NO

## V1.15 Failure Mode

V1.15 verified accessibility repairs with broad P6 replay status plus failure-list target matching. When Search and Select were sibling failures in the same P6 accessibility check, repairing one control could leave the broad check failing because the other sibling remained unnamed. The repaired target then disappeared from `missingControlNames`, but V1.15 had no positive target evidence to prove its current state and reported `TARGET_NOT_FOUND`.

## V1.16 Change

V1.16 adds target-specific P6 evidence. P6 BrowserSamples can now include `accessibility.allControls`, and P6 exposes `evaluate_accessibility_target(...)`. P7 calls this evaluator after fresh BrowserSample capture and records `targetVerification` beside the broad replay result. The evaluator reports `TARGET_FOUND_PASS`, `TARGET_FOUND_FAIL`, `TARGET_NOT_FOUND`, `TARGET_AMBIGUOUS`, `CONTEXT_MISMATCH`, or `EVIDENCE_UNAVAILABLE`.

## P6 Semantics Reuse

The target evaluator uses the same accessible-name sources as the P6 collector/check: visible text/value, `aria-label`, `title`, and associated label. P6 findings are still generated only from `missingControlNames`; full P6 PASS/FAIL behavior is preserved. Placeholder-only evidence is not a target PASS.

## KEEP Policy

For `P6-ACCESSIBILITY-BASIC`, P7 KEEP eligibility can now accept `TARGET_FOUND_PASS` even when `overallCheckStatus = FAIL`, provided the failure is due to sibling controls and all existing gates pass: functional source patch, local build, Docker/runtime freshness, target evidence, transaction safety, and regression guard. Sibling findings remain open and full P6 remains required before delivery.

## Dry V1.15 Replay

The dry replay artifacts are under `requirement-workflow/runs/pet-clinic-final-p7-v1.15-acceptance/p7-v1.16-target-specific-verification-hardening/`. Stored V1.15 samples are insufficient to retrospectively prove Search/Select target PASS because they contain failure-only sibling evidence rather than `allControls`. V1.16 therefore refuses to infer PASS from absence alone; future fresh samples provide the required exact target evidence.

## Safety Preservation

Search, Select, and Upload exact-DOM repair generation was not changed. Docker runtime identity, running image observer, transaction/rollback behavior, repair attempt budgets, and orchestrator repair-round budgets were not changed. No reference customer functional source was patched during hardening.

## Next Acceptance Recommendation

Run the next independent fresh pet-clinic end-to-end acceptance with Orchestrator V1.0, P6 V1.1, P7 V1.16, P8 V1.0, and max repair rounds set to 2.
