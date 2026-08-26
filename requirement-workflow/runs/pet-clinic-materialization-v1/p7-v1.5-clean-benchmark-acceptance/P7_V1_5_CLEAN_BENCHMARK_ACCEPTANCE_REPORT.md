# P7 V1.5 Clean Benchmark Acceptance Report

## Verdict
P7 Version = 1.5
Clean Benchmark Restored = YES
Original P6 Findings = 5
Original Repair Groups = 4
Repair Groups Attempted = 4
Repair Groups Kept = 0
Repair Groups Rolled Back Ineffective = 1
Repair Groups Rolled Back Regression = 0
Repair Groups Rolled Back Unverifiable = 3
Repair Groups Failed Execution = 0
Full-Fidelity Samples Planned = 12
Full-Fidelity Samples Collected = 0
Full-Fidelity Sample Collection Failures = 12
Single Checks Executed From Full-Fidelity Samples = 0
Source-Compatibility Diagnostic Samples = 15
Diagnostic-Only Samples Used To Authorize KEEP = 0
Historical Evidence Used As Post-Patch Actual = 0
Unsafe Approximate Keeps = 0
Post-V1.5 P5 Status = PASS
Post-V1.5 P6 Status = REPAIR_REQUIRED
Original Findings Resolved = 0
Original Findings Partially Resolved = 0
Original Findings Still Open = 2
Original Findings Rolled Back Unrepaired = 3
Original Findings Blocked = 0
Replay/Full-P6 Comparable Contexts = 0
Replay/Full-P6 Agreements = 0
Replay/Full-P6 Disagreements = 0
Replay/Full-P6 Agreement Rate = 0.0
False Positive Local Effectiveness Predictions = 0
Unsafe Ineffective Patches Kept = 0
True Regressions Caused By P7 V1.5 = 0
Framework Changes During Benchmark = 0
Upstream Artifact Changes During Benchmark = 0
MANUAL_BYPASS = 0
Giant bespoke implementation prompt fallback count = 0
Generated/Synthetic Demo Images: 0
P7_V1_5_FULL_FIDELITY_ACCEPTANCE = FAIL
VALIDATE_REPAIR_REVALIDATE_LOOP = NOT_CONVERGED
P7_FREEZE_RECOMMENDATION = HARDEN_P6_SAMPLE_PIPELINE

## Restore

P4 V1.7 restore passed with TRUE_MATERIALIZER, semantic materialization, runtime verification, runtime policy verification, backend/frontend builds, healthy MySQL/backend, and reachable frontend. Prior P7 markers were absent from the four required clean-state files.

## Original Groups

- P6-RG-001: CUSTOMER_CODE / LAYOUT_REPAIR / P3 / findings=['P6-ACCESSIBILITY-BASIC-DD05C9AE'] / routes=['/account']
- P6-RG-002: CUSTOMER_CODE / LAYOUT_REPAIR / P3 / findings=['P6-ACCESSIBILITY-BASIC-95168D12'] / routes=['/resources']
- P6-RG-003: CUSTOMER_CODE / LOGIN_UX_REPAIR / P2 / findings=['P6-LOGIN-UX-8E26DE44'] / routes=['/login']
- P6-RG-004: CUSTOMER_CODE / RESPONSIVE_REPAIR / P1 / findings=['P6-HORIZONTAL-OVERFLOW-724AAF9B', 'P6-HORIZONTAL-OVERFLOW-C645041B'] / routes=['/admin']

## P7 V1.5 Behavior

P7 V1.5 did not use historical evidence as current actual and did not allow diagnostic source-compatibility evidence to authorize KEEP. All diagnostic `CURRENT_RUNTIME_SOURCE_COMPATIBILITY` samples were rejected with `FULL_FIDELITY_SAMPLE_REQUIRED`.

However, the frozen P7 V1.5 agent did not invoke a live authoritative P6 BrowserSample collector during repair attempts. Therefore `Full-Fidelity Samples Collected = 0` and `Single Checks Executed From Full-Fidelity Samples = 0`. This fails the acceptance requirement that local KEEP/ROLLBACK decisions be proven against full-fidelity P6 samples.

## Post-Revalidation

Post-P7 P5: PASS with 0 findings.
Post-P7 P6: REPAIR_REQUIRED with 2 findings.

Post-P7 P6 findings:

- P6-LOGIN-UX-8E26DE44: P6-LOGIN-UX / LOGIN_UX / ORIGINAL_STILL_OPEN / roles=[] / routes=['/login']
- P6-ACCESSIBILITY-BASIC-95168D12: P6-ACCESSIBILITY-BASIC / ACCESSIBILITY_BASIC / ORIGINAL_STILL_OPEN / roles=['OWNER'] / routes=['/resources']

## Agreement

No comparable local full-fidelity replay contexts existed because P7 collected zero P6 BrowserSample samples. This is not counted as a false positive, but it is a hard acceptance failure for V1.5 full-fidelity replay acceptance.

## Freeze Decision

Recommendation: `HARDEN_P6_SAMPLE_PIPELINE`. V1.5 safety gates correctly prevent unsafe keeps, but the repair agent still needs an integrated authoritative current-runtime P6 BrowserSample collection path before it can be frozen as the single-round repair engine.
