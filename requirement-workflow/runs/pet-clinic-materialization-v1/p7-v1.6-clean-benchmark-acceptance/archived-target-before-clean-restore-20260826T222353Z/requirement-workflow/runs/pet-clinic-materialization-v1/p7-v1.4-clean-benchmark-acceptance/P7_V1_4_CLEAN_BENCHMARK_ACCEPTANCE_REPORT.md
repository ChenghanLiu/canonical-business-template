# P7 V1.4 Clean Benchmark Acceptance Report

P7 Version = 1.4
Clean Benchmark Restored = YES
Original P6 Findings = 5
Original Repair Groups = 4
Repair Groups Attempted = 4
Repair Groups Kept = 2
Repair Groups Rolled Back Ineffective = 2
Repair Groups Rolled Back Regression = 0
Repair Groups Rolled Back Unverifiable = 0
Repair Groups Failed Execution = 0
Fresh Evidence Captures Planned = 12
Fresh Evidence Captures Attempted = 21
Fresh Evidence Captures Passed = 21
Fresh Evidence Captures Failed = 0
Fresh Validator Replays = 12
Fresh Validator Replay Passed = 6
Fresh Validator Replay Failed = 6
Stale Runtime Bundle Detections = 0
Stale Replay Evidence Rejected = 0
Historical Evidence Used As Post-Patch Actual = 0
Unsafe Approximate Keeps = 0
Post-V1.4 P5 Status = PASS
Post-V1.4 P6 Status = REPAIR_REQUIRED
Original Findings Resolved = 2
Original Findings Partially Resolved = 0
Original Findings Still Open = 3
Unsafe Ineffective Patches Kept = 1
False Positive Local Effectiveness Predictions = 1
False Negative Local Effectiveness Predictions = 0
True Regressions Caused By P7 V1.4 = 0
Framework Changes During Benchmark = 0
Upstream Artifact Changes During Benchmark = 0
MANUAL_BYPASS = 0
Giant bespoke implementation prompt fallback count = 0
Generated/Synthetic Demo Images: 0
P7_V1_4_FRESH_REPLAY_ACCEPTANCE = FAIL
VALIDATE_REPAIR_REVALIDATE_LOOP = NOT_CONVERGED
P7_FREEZE_RECOMMENDATION = HARDEN_FRESH_REPLAY

## Restore Gate
P4 V1.7 clean restore passed with TRUE_MATERIALIZER, semanticMaterializationVerified=true, runtimeVerified=true, runtimePolicyVerified=true, materializationEvidenceComplete=true, backendBuildVerified=true, frontendBuildVerified=true, nextPhaseAllowed=P5, and Docker services healthy/reachable.

## Original Repair Groups
- `P6-RG-001` CUSTOMER_CODE / LAYOUT_REPAIR / P3 / findings=['P6-ACCESSIBILITY-BASIC-DD05C9AE'] / routes=['/account']
- `P6-RG-002` CUSTOMER_CODE / LAYOUT_REPAIR / P3 / findings=['P6-ACCESSIBILITY-BASIC-95168D12'] / routes=['/resources']
- `P6-RG-003` CUSTOMER_CODE / LOGIN_UX_REPAIR / P2 / findings=['P6-LOGIN-UX-8E26DE44'] / routes=['/login']
- `P6-RG-004` CUSTOMER_CODE / RESPONSIVE_REPAIR / P1 / findings=['P6-HORIZONTAL-OVERFLOW-724AAF9B', 'P6-HORIZONTAL-OVERFLOW-C645041B'] / routes=['/admin']

## Local Replay Accuracy
P7 V1.4 correctly separated historical baseline evidence from post-patch replay evidence: historical misuse count is 0. Fresh capture counters and replay counters were populated, and no stale evidence was accepted.

However, the kept `P6-RG-004` admin overflow repair is a false-positive local effectiveness prediction. P7 local replay passed `P6-HORIZONTAL-OVERFLOW` for RECEPTION and ADMIN `/admin` mobile contexts, but full post-P7 P6 with fresh headless Chrome evidence still reports both original overflow findings with the same fingerprints: `P6-HORIZONTAL-OVERFLOW-724AAF9B` and `P6-HORIZONTAL-OVERFLOW-C645041B`.

This means V1.4 fresh replay is not yet sufficiently aligned with full browser P6 for this class. The local replay evidence was recorded as `CURRENT_RUNTIME_SOURCE_COMPATIBILITY`, not an actual browser geometry capture from the served bundle.

## Original Finding Closure
- `P6-HORIZONTAL-OVERFLOW-724AAF9B`: STILL_OPEN
- `P6-HORIZONTAL-OVERFLOW-C645041B`: STILL_OPEN
- `P6-LOGIN-UX-8E26DE44`: RESOLVED
- `P6-ACCESSIBILITY-BASIC-DD05C9AE`: RESOLVED
- `P6-ACCESSIBILITY-BASIC-95168D12`: STILL_OPEN_SAME_ROOT_REEXPRESSED_AS_P6-ACCESSIBILITY-BASIC-D2D7CF1F

## Group Effectiveness
- `P6-RG-004`: INEFFECTIVE_KEPT_FALSE_POSITIVE_LOCAL_REPLAY
- `P6-RG-003`: EFFECTIVE
- `P6-RG-001`: SAFELY_ROLLED_BACK_INEFFECTIVE_FULL_P6_DID_NOT_REPRODUCE_ORIGINAL_ACCOUNT_FINDING
- `P6-RG-002`: SAFELY_ROLLED_BACK_INEFFECTIVE_STILL_OPEN_SAME_ROOT

## Post-Revalidation
P5 V1.1 post-P7 status: PASS, findings: 0, repair groups: 0.
P6 V1 post-P7 status: REPAIR_REQUIRED, findings: 3, repair groups: 2. Coverage: 4 roles, 3 viewports, 24 pages.

## New Findings
- `P6-ACCESSIBILITY-BASIC-D2D7CF1F`: SAME_ROOT_REEXPRESSED for OWNER `/resources`; it includes the original `el-select__input` issue plus `el-input__inner`.

## Freeze Decision
P7 V1.4 should not be frozen as the single-round repair engine. The ownership, transactional rollback, historical-evidence separation, and unsafe approximate keep gates behaved correctly, but local fresh replay produced one ineffective kept patch. Recommendation: `HARDEN_FRESH_REPLAY`.

## Verdict
P7 V1.4 fresh replay acceptance: FAIL.
Validate-repair-revalidate loop: NOT_CONVERGED.
