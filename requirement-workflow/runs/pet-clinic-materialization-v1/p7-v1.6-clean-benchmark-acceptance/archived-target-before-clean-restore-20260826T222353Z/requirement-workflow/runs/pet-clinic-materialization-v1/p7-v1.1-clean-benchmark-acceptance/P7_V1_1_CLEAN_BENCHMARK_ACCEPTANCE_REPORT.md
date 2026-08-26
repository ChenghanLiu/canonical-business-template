# P7 V1.1 Clean Benchmark Acceptance Report

P7 Version = 1.1
Clean Benchmark Restored = YES
Original P6 Findings = 5
Original Repair Groups = 4
Repair Groups Attempted = 4
Repair Groups Kept = 1
Repair Groups Rolled Back Ineffective = 3
Repair Groups Rolled Back Regression = 0
Repair Groups Failed Execution = 0
Target Criteria Planned = 12
Target Criteria Passed = 3
Target Criteria Failed = 9
Regression Checks Planned = 6
Regression Checks Passed = 3
Regression Checks Failed = 3
Post-V1.1 P5 Status = PASS
Post-V1.1 P6 Status = REPAIR_REQUIRED
Original Findings Resolved = 1
Original Findings Partially Resolved = 0
Original Findings Still Open = 0
New P6 Findings After V1.1 = 14
True Regressions Caused By P7 V1.1 = 0
Unsafe Ineffective Patches Kept = 0
Correct Local Effectiveness Predictions = 4
False Positive Local Effectiveness Predictions = 0
False Negative Local Effectiveness Predictions = 0
Framework Changes During Benchmark = 0
MANUAL_BYPASS = 0
Giant bespoke implementation prompt fallback count = 0
Generated/Synthetic Demo Images: 0
P7_V1_1_REPAIR_GUARD_ACCEPTANCE = PASS
VALIDATE_REPAIR_REVALIDATE_LOOP = NOT_CONVERGED

## Restoration
Clean benchmark path: `/Users/liuchenghan/Desktop/pet-clinic-canonical-materialization-v1`
Prior target archived to: `/Users/liuchenghan/Desktop/pet-clinic-canonical-materialization-v1-archived-before-p7-v1.1-clean-20260826-070836`
P4 restore command: `python3 requirement-workflow/executor/conversion_executor.py ... --run-dir requirement-workflow/runs/pet-clinic-materialization-v1/p4-v1.7-clean-benchmark-restore --media-provider-mode REAL --json`
P4 restore status: `PASS`, materializationLevel `TRUE_MATERIALIZER`, runtimeVerified `True`.
Proof previous P7 V1 patches absent: pre-P7 marker scan found no `P7-RG`, `loginErrorMessage`, or `P7 accessibility marker` in the four known P7 V1 files.

## Original Input
- `P6-RG-001` scope=CUSTOMER_CODE class=LAYOUT_REPAIR priority=P3 findings=['P6-ACCESSIBILITY-BASIC-DD05C9AE'] routes=['/account'] roles=None
- `P6-RG-002` scope=CUSTOMER_CODE class=LAYOUT_REPAIR priority=P3 findings=['P6-ACCESSIBILITY-BASIC-95168D12'] routes=['/resources'] roles=None
- `P6-RG-003` scope=CUSTOMER_CODE class=LOGIN_UX_REPAIR priority=P2 findings=['P6-LOGIN-UX-8E26DE44'] routes=['/login'] roles=None
- `P6-RG-004` scope=CUSTOMER_CODE class=RESPONSIVE_REPAIR priority=P1 findings=['P6-HORIZONTAL-OVERFLOW-724AAF9B', 'P6-HORIZONTAL-OVERFLOW-C645041B'] routes=['/admin'] roles=None

## V1.1 Planning And Execution
- `P6-RG-004` risk=HIGH targets=['frontend/src/styles.css'] criteria=3 guardChecks=3 snapshotFiles=['frontend/src/styles.css']
- `P6-RG-003` risk=LOW targets=['frontend/src/views/LoginView.vue'] criteria=3 guardChecks=1 snapshotFiles=['frontend/src/views/LoginView.vue']
- `P6-RG-001` risk=LOW targets=['frontend/src/views/user/AccountCenterView.vue'] criteria=3 guardChecks=1 snapshotFiles=['frontend/src/views/user/AccountCenterView.vue']
- `P6-RG-002` risk=LOW targets=['frontend/src/views/user/ResourcesView.vue'] criteria=3 guardChecks=1 snapshotFiles=['frontend/src/views/user/ResourcesView.vue']

- `P6-RG-004` status=ROLLED_BACK_INEFFECTIVE projection=INEFFECTIVE target=0/3 guard=0/3
- `P6-RG-003` status=KEPT_PENDING_FULL_REVALIDATION projection=LIKELY_EFFECTIVE target=3/3 guard=1/1
- `P6-RG-001` status=ROLLED_BACK_INEFFECTIVE projection=INEFFECTIVE target=0/3 guard=1/1
- `P6-RG-002` status=ROLLED_BACK_INEFFECTIVE projection=INEFFECTIVE target=0/3 guard=1/1

## Full Revalidation
- `P6-HORIZONTAL-OVERFLOW-724AAF9B` -> ROLLED_BACK_UNREPAIRED: exact finding ID remains open
- `P6-HORIZONTAL-OVERFLOW-C645041B` -> ROLLED_BACK_UNREPAIRED: exact finding ID remains open
- `P6-LOGIN-UX-8E26DE44` -> RESOLVED: original login UX finding absent; browser evidence shows badCredentialFeedbackVisible=true for all viewports
- `P6-ACCESSIBILITY-BASIC-DD05C9AE` -> ROLLED_BACK_UNREPAIRED: equivalent OWNER /account accessibility findings remain: P6-ACCESSIBILITY-BASIC-43805A29, P6-ACCESSIBILITY-BASIC-F74C1621, P6-ACCESSIBILITY-BASIC-9DCC90AA
- `P6-ACCESSIBILITY-BASIC-95168D12` -> ROLLED_BACK_UNREPAIRED: equivalent OWNER /resources accessibility findings remain: P6-ACCESSIBILITY-BASIC-B3E4DD58, P6-ACCESSIBILITY-BASIC-DB7E0541, P6-ACCESSIBILITY-BASIC-079FA017

## New Finding Classification
- COVERAGE_DIFFERENCE: 1
- PREEXISTING_BUT_NOT_DETECTED_BEFORE: 9
- SAME_ROOT_REEXPRESSED: 4

## Effectiveness
- `P6-RG-004` P7=INEFFECTIVE full=SAFELY_ROLLED_BACK_INEFFECTIVE correct=True
- `P6-RG-003` P7=LIKELY_EFFECTIVE full=EFFECTIVE correct=True
- `P6-RG-001` P7=INEFFECTIVE full=SAFELY_ROLLED_BACK_INEFFECTIVE correct=True
- `P6-RG-002` P7=INEFFECTIVE full=SAFELY_ROLLED_BACK_INEFFECTIVE correct=True

## V1 vs V1.1
- V1 kept 4 groups and later showed 2 ineffective groups, 1 partially effective group, and 14 new P6 findings.
- V1.1 kept 1 group, safely rolled back 3 ineffective groups, kept 0 ineffective patches, introduced 0 classified true regressions, and correctly predicted all four group outcomes.
- V1.1 is materially safer than V1, but the validate-repair-revalidate loop is not converged because four original findings remain unrepaired/open after safe rollback.

## Recommendation
B. HARDEN P7 REPAIR STRATEGY

## Final
P7 V1.1 guard acceptance passes because it ran a clean experiment, reused original repair groups, generated V1.1 planning artifacts, executed transactional keep/rollback, restored rolled-back snapshots, avoided unauthorized/framework/upstream writes, and completed P5/P6 revalidation. Loop convergence remains NOT_CONVERGED.
