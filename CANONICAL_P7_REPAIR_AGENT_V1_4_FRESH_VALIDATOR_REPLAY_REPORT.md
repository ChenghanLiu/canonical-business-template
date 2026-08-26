# Canonical P7 Repair Agent V1.4 Fresh Validator Replay Report

P7 Version = 1.4
Fresh Validator Replay Implemented = YES
Replay Context Separated From Replay Evidence = YES
Historical Evidence Allowed As Post-Patch Actual = NO
Fresh Browser Evidence Capture Implemented = YES
Current Runtime Asset Freshness Verification Implemented = YES
Stale Runtime Bundle Detection Implemented = YES
Stale Replay Evidence Rejection Implemented = YES
Fresh Capture Failure Falls Back To Historical Evidence = NO
V1.3 Fidelity Policy Preserved = YES
V1.2 Repair Strategy Preserved = YES
V1.1 Transactional Guard Preserved = YES
Customer Benchmark Mutations During Hardening = 0
Pet Clinic Full V1.4 Clean Benchmark Performed = NO
MANUAL_BYPASS = 0
Giant bespoke implementation prompt fallback count = 0

## Scope

This hardening pass updated only the canonical framework/tooling under `/Users/liuchenghan/Desktop/canonical-business-template`. The required customer benchmark path `/Users/liuchenghan/Desktop/pet-clinic-canonical-materialization-v1` was inspected for existence only and was not mutated. No final P7 V1.4 clean benchmark was run.

## Root Cause

P7 V1.3 preserved original validator check context, but it replayed checks against `ctx.replay_browser_evidence`, which was loaded from the historical P6 `browser-evidence.json`. That allowed old evidence to be treated as if it were post-patch actual runtime evidence.

## V1.4 Fix

`--replay-browser-evidence-file` is now baseline context only. V1.4 adds `--fresh-replay-evidence-file` for supplied fresh post-patch browser evidence and a current-runtime compatibility capture path for bounded local replay fixtures. Fresh evidence must match the current repair group, attempt id, and patch hash when those fields are supplied. Stale runtime bundles, stale replay evidence, capture failures, and role/route/viewport mismatches block KEEP and do not fall back to historical evidence.

## Acceptance Preservation

V1.1 transactional behavior remains in place: each group snapshots, patches, validates, keeps, retries, or rolls back as a transaction.

V1.2 strategy behavior remains in place: root-cause-guided repair strategies and bounded retries were not widened.

V1.3 fidelity behavior remains in place: replayable validator checks still require exact replay pass for KEEP; approximate local checks do not override failed exact replay.

## Pet Clinic Dry Preview

Dry preview artifact:

`requirement-workflow/runs/pet-clinic-materialization-v1/p7-v1.4-fresh-replay-hardening/p7-v1.4-pet-clinic-dry-fresh-replay-preview.yaml`

Original P6 groups previewed:

- `P6-RG-004` / `P6-HORIZONTAL-OVERFLOW`: fresh `/admin` geometry capture for RECEPTION and ADMIN at 390x844 required.
- `P6-RG-003` / `P6-LOGIN-UX`: fresh `/login` invalid-credential browser capture required.
- `P6-RG-001` / `P6-ACCESSIBILITY-BASIC`: fresh OWNER `/account` Element Plus upload accessible-name capture required.
- `P6-RG-002` / `P6-ACCESSIBILITY-BASIC-95168D12`: baseline `input.el-select__input[type=text]` missing accessible name is not reusable as post-patch actual; fresh recipe is OWNER login -> `/resources` -> original viewport -> current Element Plus select DOM -> accessible-name evidence -> P6-ACCESSIBILITY-BASIC -> PASS/FAIL.

## Validator Quality Review

The V1.3 validator guidance correctly identified that exact replay should be required, and it correctly rejected the old P6-RG-002 false positive during clean acceptance. The weakness was not in the P6 single-check replay itself; it was in P7 replay evidence sourcing.

False positive found: P7 V1.3 could treat historical P6 evidence as post-patch actual evidence.

False negative found: none added by this pass. V1.4 adds stale replay and capture-failure tests to prevent the known bypass.

Evidence understandability: sufficient. The V1.3 acceptance artifacts made the stale-evidence root cause traceable to the `ctx.replay_browser_evidence` replay path.

## Tests

Focused repair-agent tests:

`python3 -m unittest requirement-workflow/repair/tests/test_repair_agent.py`

Result: PASS, 23 tests.

Broader focused workflow tests:

`python3 -m unittest requirement-workflow/repair/tests/test_repair_agent.py requirement-workflow/visual-validator/tests/test_visual_qa_agent.py requirement-workflow/validator/tests/test_validation_agent.py requirement-workflow/tests/test_validate_workflow_artifacts.py`

Result: PASS, 63 tests.

## Files Changed

- `requirement-workflow/repair/repair_agent.py`
- `requirement-workflow/repair/tests/test_repair_agent.py`
- `requirement-workflow/repair/README.md`
- `requirement-workflow/schemas/p7-repair-plan.schema.yaml`
- `requirement-workflow/schemas/p7-repair-result.schema.yaml`
- `requirement-workflow/runs/pet-clinic-materialization-v1/p7-v1.4-fresh-replay-hardening/p7-v1.4-pet-clinic-dry-fresh-replay-preview.yaml`
- `CANONICAL_P7_REPAIR_AGENT_V1_4_FRESH_VALIDATOR_REPLAY_REPORT.md`

## Not Performed

- No customer benchmark mutation.
- No final P7 V1.4 clean benchmark.
- No P8 or orchestration implementation.
- No new broad repair strategies.
