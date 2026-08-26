# Canonical P7 Repair Agent V1.1 Hardening Report

## Evidence Read First
- Original P6: `requirement-workflow/runs/pet-clinic-materialization-v1/p6-v1-visual-validation/`
- P7 V1 repair: `requirement-workflow/runs/pet-clinic-materialization-v1/p7-v1-repair/`
- Post-P7 P5: `requirement-workflow/runs/pet-clinic-materialization-v1/p5-v1.1-post-p7-revalidation/`
- Post-P7 P6: `requirement-workflow/runs/pet-clinic-materialization-v1/p6-v1-post-p7-revalidation/`
- Post-P7 comparison: `requirement-workflow/runs/pet-clinic-materialization-v1/post-p7-v1-revalidation/`

## New Finding Classification
newFindingsAnalyzed = 14
TRUE_REGRESSION_CAUSED_BY_P7 = 0
PREEXISTING_BUT_NOT_DETECTED_BEFORE = 9
SAME_ROOT_REEXPRESSED = 4
COVERAGE_DIFFERENCE = 1
VALIDATOR_NOISE = 0
UNKNOWN = 0

No finding was classified as `TRUE_REGRESSION_CAUSED_BY_P7`; causality evidence was insufficient for that label. The most important hardening lesson is still that P7 V1 kept ineffective repairs because it treated build success as enough.

## V1.1 Framework Changes
- Bumped P7 from `1.0` to `1.1`.
- Added repair-plan `impactAnalysis`, `successCriteria`, `regressionGuardPlan`, and `snapshot` fields.
- Added transactional group execution with rollback for ineffective, regressive, or failed repairs.
- Added result counters for kept groups, rollback reasons, target criteria, and regression checks.
- Changed revalidation handoff so only kept groups are listed as repaired-pending revalidation; rolled-back findings stay unrepaired.
- Documented V1.1 behavior in `requirement-workflow/repair/README.md`.
- Updated P7 schemas and tests.

## Guard Behavior
- `buildSafetyPassed`, `targetCriteriaPassed`, and `regressionGuardPassed` are tracked separately.
- `KEPT_PENDING_FULL_REVALIDATION` is emitted only when the local safety gate, target criteria, and bounded regression guard pass.
- Browser-dependent/high-risk checks are not confidently kept without bounded browser-equivalent evidence.
- Rolled-back groups restore exact pre-group file contents from the snapshot.

## Tests
- `python3 -m unittest requirement-workflow/repair/tests/test_repair_agent.py` passed: 12 tests.

## Truncated Source Brief Note
The pasted task brief ended mid-counter after `trueRegressionsCaused`; this report preserves all complete requirements visible in the brief and does not invent missing counter names.
