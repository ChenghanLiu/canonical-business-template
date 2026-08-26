# Canonical P7 Repair Agent V1.3 Local Effectiveness Fidelity Report

## Scope

- Framework source: `/Users/liuchenghan/Desktop/canonical-business-template`
- Customer benchmark reference: `/Users/liuchenghan/Desktop/pet-clinic-canonical-materialization-v1`
- Mode: framework hardening only
- P7 Version: `1.3`
- Full P7 V1.3 clean benchmark performed: `NO`
- P8 implemented: `NO`
- Final orchestrator implemented: `NO`
- Customer benchmark mutations during hardening: `0`

## V1.2 Acceptance Review

Reviewed:

- `requirement-workflow/runs/pet-clinic-materialization-v1/p7-v1.2-clean-benchmark/P7_V1_2_CLEAN_BENCHMARK_ACCEPTANCE_REPORT.md`
- `requirement-workflow/runs/pet-clinic-materialization-v1/p7-v1.2-clean-benchmark/repair-plan.json`
- `requirement-workflow/runs/pet-clinic-materialization-v1/p7-v1.2-clean-benchmark/repair-result.json`
- `requirement-workflow/runs/pet-clinic-materialization-v1/p6-v1-visual-validation/visual-validation-result.json`
- `requirement-workflow/runs/pet-clinic-materialization-v1/p6-v1-post-p7-v1.2-revalidation/visual-validation-result.json`

The V1.2 false positive gap was confirmed in repair group `P6-RG-002`:

- Original finding: `P6-ACCESSIBILITY-BASIC-95168D12`
- Original check: `P6-ACCESSIBILITY-BASIC`
- Role/route: `OWNER` `/resources`
- Viewports: `1440x900`, `1280x720`, `390x844`
- Original condition: rendered `input.el-select__input[type=text]` had no accessible name.
- V1.2 local target proxy: source-text marker/`aria-label` search in `ResourcesView.vue`.
- V1.2 kept the patch even though the subsequent P6 run still found the same rendered Element Plus input accessibility defect, now fingerprinted as `P6-ACCESSIBILITY-BASIC-91CC4BE3`.

Information lost by V1.2 local validation:

- Validator check identity and version.
- Original role, route, viewport, auth/data state.
- Rendered selector/logical element.
- Original expected/actual condition.
- P6 PASS semantics for the specific check.

## Implementation Summary

P7 V1.3 preserves V1.2 strategy breadth and V1.1 transactional safety, then adds validator-derived local effectiveness.

Implemented in `requirement-workflow/visual-validator/visual_qa_agent.py`:

- `SINGLE_CHECK_STATUSES`: `PASS`, `FAIL`, `BLOCKED_ENVIRONMENT`, `CONTEXT_MISMATCH`, `NOT_REPLAYABLE`.
- `check_definition_by_id`, `viewport_matches`, `context_fingerprint`.
- `SingleCheckReplayContext`.
- `single_check_replay(...)`, which resolves the existing P6 `CheckDefinition`, filters browser evidence by original role/route/viewport, and invokes the original P6 check runner instead of redefining PASS semantics.
- CLI support: `--single-check`, `--finding-context`, `--single-check-output`.

Implemented in `requirement-workflow/repair/repair_agent.py`:

- Version bumped to `1.3`.
- New group outcome: `ROLLED_BACK_UNVERIFIABLE`.
- New plan fields:
  - `validatorCheckContexts`
  - `validationFidelityPlan`
  - `requiredReplayChecks`
- New result/journal fields:
  - `validatorReplayChecks`
  - `validationFidelity`
  - `keepEligibility`
- New counters:
  - `validatorChecksPlanned`
  - `validatorChecksReplayed`
  - `validatorChecksPassed`
  - `validatorChecksFailed`
  - `validatorChecksContextMismatch`
  - `validatorChecksNotReplayable`
  - `exactCheckReplays`
  - `semanticallyEquivalentChecks`
  - `approximateLocalChecks`
  - `notReplayableChecks`
  - `unsafeApproximateKeeps`
- P7 now reuses P6 single-check replay when original check context exists.
- P7 no longer keeps a patch when validator replay fails or when required validator context cannot be replayed with sufficient fidelity.

Schema/docs updated:

- `requirement-workflow/schemas/p7-repair-plan.schema.yaml`
- `requirement-workflow/schemas/p7-repair-result.schema.yaml`
- `requirement-workflow/repair/README.md`

## Fidelity Policy

Supported fidelity levels:

- `EXACT_CHECK_REPLAY`
- `SEMANTICALLY_EQUIVALENT_CHECK`
- `APPROXIMATE_LOCAL_CHECK`
- `NOT_REPLAYABLE`

Supported replay statuses:

- `PASS`
- `FAIL`
- `BLOCKED_ENVIRONMENT`
- `CONTEXT_MISMATCH`
- `NOT_REPLAYABLE`

Keep policy:

- If a P6 finding carries replayable validator identity/context, P7 requires exact P6 single-check replay to pass before `KEEP`.
- Replay `FAIL` prevents keep and is treated as ineffective.
- `CONTEXT_MISMATCH`, `BLOCKED_ENVIRONMENT`, and `NOT_REPLAYABLE` prevent keep and become `ROLLED_BACK_UNVERIFIABLE`.
- Approximate local checks remain available only when no validator replay context exists.
- Unsafe approximate keeps target: `0`.

## Regression Fixture

Mandatory V1.2 resources accessibility false-positive fixture: `PASS`.

Fixture behavior verified:

- Local source proxy can pass.
- P6 replay for `P6-ACCESSIBILITY-BASIC` on `OWNER` `/resources` `390x844` still sees `input.el-select__input[type=text]` missing an accessible name.
- V1.3 does not keep the patch.
- V1.3 records exact replay failure and `unsafeApproximateKeeps = 0`.

Dry fidelity preview created:

- `requirement-workflow/runs/pet-clinic-materialization-v1/p7-v1.3-fidelity-hardening/p7-v1.3-pet-clinic-dry-fidelity-preview.yaml`

Preview covers all original four repair groups:

- `P6-RG-004`: admin responsive overflow, `P6-HORIZONTAL-OVERFLOW`.
- `P6-RG-003`: login feedback, `P6-LOGIN-UX`.
- `P6-RG-001`: account upload accessibility, `P6-ACCESSIBILITY-BASIC`.
- `P6-RG-002`: resources select accessibility false-positive case, `P6-ACCESSIBILITY-BASIC`.

## Tests

Focused replay/repair suite:

```text
python3 -m unittest requirement-workflow/visual-validator/tests/test_visual_qa_agent.py requirement-workflow/repair/tests/test_repair_agent.py
Ran 37 tests in 11.777s
OK
```

Broader targeted workflow suite:

```text
python3 -m unittest requirement-workflow/repair/tests/test_repair_agent.py requirement-workflow/visual-validator/tests/test_visual_qa_agent.py requirement-workflow/validator/tests/test_validation_agent.py requirement-workflow/tests/test_validate_workflow_artifacts.py
Ran 62 tests in 17.698s
OK
```

Added/covered cases:

- P6 single-check replay `PASS`.
- P6 single-check replay `FAIL`.
- P6 single-check replay `CONTEXT_MISMATCH`.
- P6 single-check replay `NOT_REPLAYABLE`.
- P7 exact replay pass permits keep.
- P7 V1.2 resources accessibility false positive rolls back on replay failure.
- P7 context mismatch does not keep.
- P7 missing replay evidence does not keep.
- V1.1/V1.2 repair behavior remains covered in the same suite.

## Files Changed

Framework/tooling files changed:

- `requirement-workflow/visual-validator/visual_qa_agent.py`
- `requirement-workflow/visual-validator/tests/test_visual_qa_agent.py`
- `requirement-workflow/repair/repair_agent.py`
- `requirement-workflow/repair/tests/test_repair_agent.py`
- `requirement-workflow/schemas/p7-repair-plan.schema.yaml`
- `requirement-workflow/schemas/p7-repair-result.schema.yaml`
- `requirement-workflow/repair/README.md`
- `requirement-workflow/runs/pet-clinic-materialization-v1/p7-v1.3-fidelity-hardening/p7-v1.3-pet-clinic-dry-fidelity-preview.yaml`
- `CANONICAL_P7_REPAIR_AGENT_V1_3_LOCAL_EFFECTIVENESS_FIDELITY_REPORT.md`

Customer benchmark files changed:

- None in this V1.3 hardening pass.

## Acceptance Matrix

| Requirement | Status |
| --- | --- |
| P7 1.2 -> 1.3 version bump | PASS |
| V1.2 acceptance reviewed first | PASS |
| False-positive gap identified | PASS |
| Validator identity/context preserved in repair plan | PASS |
| `validatorCheckContexts` added | PASS |
| `validationFidelityPlan` added | PASS |
| `requiredReplayChecks` added | PASS |
| P6 single-check replay interface added | PASS |
| P7 reuses P6 check logic | PASS |
| P7 does not redefine P6 PASS semantics | PASS |
| Replay statuses implemented | PASS |
| Fidelity levels implemented | PASS |
| Result counters implemented | PASS |
| Journal/result replay evidence fields implemented | PASS |
| `ROLLED_BACK_UNVERIFIABLE` implemented | PASS |
| V1.2 resources accessibility false-positive fixture | PASS |
| Unsafe approximate keeps target `0` | PASS |
| Pet-clinic dry fidelity preview, no customer mutation | PASS |
| Full P7 V1.3 clean benchmark avoided | PASS |
| P8/final orchestrator avoided | PASS |

## Final Status

- Local Effectiveness Fidelity Hardening Implemented: `YES`
- P6 Single-Check Replay Interface Implemented: `YES`
- Validator-Derived Success Criteria Implemented: `YES`
- V1.2 Resources Accessibility False Positive Fixture: `PASS`
- Unsafe Approximate Keeps Target: `0`
- Full P7 V1.3 Clean Benchmark Performed: `NO`
- Customer Benchmark Mutations During Hardening: `0`
- P8 Implemented: `NO`
- Final Orchestrator Implemented: `NO`
