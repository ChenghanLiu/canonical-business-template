# Canonical P7 Repair Agent V1.2 Strategy Hardening Report

P7 Version = 1.2
P7 V1.1 Ineffective Groups Analyzed = 3
Repair Strategy Registry Implemented = YES
Root Cause Hypothesis Model Implemented = YES
Failure-Guided Retry Implemented = YES
Bounded Repair Attempts Per Group = 3
Identical Failed Retry Allowed = NO
V1.1 Regression Guard Preserved = YES
Customer Benchmark Mutations During Hardening = 0
MANUAL_BYPASS = 0
Giant bespoke implementation prompt fallback count = 0
Pet Clinic Full V1.2 Clean Benchmark Performed = NO

## Scope

Framework source: `/Users/liuchenghan/Desktop/canonical-business-template`

Customer reference: `/Users/liuchenghan/Desktop/pet-clinic-canonical-materialization-v1`

This pass hardened P7 only. It did not run a full V1.2 clean benchmark, did not mutate the pet-clinic benchmark, did not implement P8, and did not alter P1/P2/P3/P4/P5/P6 logic.

## V1.1 Failure Analysis

Machine-readable analysis:

- `requirement-workflow/runs/pet-clinic-materialization-v1/p7-v1.2-strategy-hardening/p7-v1.2-v1.1-failure-analysis.yaml`
- `requirement-workflow/runs/pet-clinic-materialization-v1/p7-v1.2-strategy-hardening/p7-v1.2-v1.1-failure-analysis.json`

Analyzed rolled-back ineffective V1.1 groups:

| Group | V1.1 status | Failure reason classified for V1.2 | Root cause confidence |
| --- | --- | --- | --- |
| P6-RG-004 | ROLLED_BACK_INEFFECTIVE | PATCH_DID_NOT_AFFECT_RENDERED_PATH | HIGH |
| P6-RG-001 | ROLLED_BACK_INEFFECTIVE | PATCH_DID_NOT_AFFECT_RENDERED_PATH | HIGH |
| P6-RG-002 | ROLLED_BACK_INEFFECTIVE | WRONG_SELECTOR_OR_COMPONENT | HIGH |

## Implementation

Files changed in P7 hardening:

- `requirement-workflow/repair/repair_agent.py`
- `requirement-workflow/repair/tests/test_repair_agent.py`
- `requirement-workflow/repair/README.md`
- `requirement-workflow/schemas/p7-repair-plan.schema.yaml`
- `requirement-workflow/schemas/p7-repair-result.schema.yaml`
- `requirement-workflow/runs/pet-clinic-materialization-v1/p7-v1.2-strategy-hardening/p7-v1.2-v1.1-failure-analysis.yaml`
- `requirement-workflow/runs/pet-clinic-materialization-v1/p7-v1.2-strategy-hardening/p7-v1.2-v1.1-failure-analysis.json`
- `requirement-workflow/runs/pet-clinic-materialization-v1/p7-v1.2-strategy-hardening/p7-v1.2-pet-clinic-strategy-preview.yaml`
- `CANONICAL_P7_REPAIR_AGENT_V1_2_STRATEGY_HARDENING_REPORT.md`

Implemented:

- P7 version upgraded to `1.2`.
- Repair strategy registry keyed by `suggestedRepairClass`.
- Failure taxonomy including wrong selector, wrong file, stale bundle, broad/narrow patch, rendered-path miss, build/runtime failure, and unknown failure.
- Root-cause hypothesis model with suspected files, components, selectors, runtime path, evidence, confidence, and explanation.
- DOM/source mapping hints for `/login`, `/account`, `/resources`, and `/admin`.
- Attempt history, initial/final hypothesis, final decision, failure reasons, and provisional effectiveness in group results.
- Bounded iterative retry with default attempt budget `3`.
- Identical failed retry rejection.
- Shortcut detection for unsafe masking patterns.
- Stale runtime bundle handling in the bounded evidence model.
- V1.1 transactional rollback and regression guard preserved.
- Plan/result schema fields for strategy and retry accounting.

## Strategy Preview

Dry preview only:

- `requirement-workflow/runs/pet-clinic-materialization-v1/p7-v1.2-strategy-hardening/p7-v1.2-pet-clinic-strategy-preview.yaml`

The preview covers the original four pet-clinic repair groups and records strategy, hypothesis, allowed files, success criteria, retry adaptation, regression guard, V1.1 failure reason, and the V1.2 behavioral difference. It did not execute repairs and did not mutate the customer benchmark.

## Tests

Focused P7 repair tests:

```text
python3 -m unittest requirement-workflow/repair/tests/test_repair_agent.py
Ran 18 tests in 2.162s
OK
```

Targeted shared suite:

```text
python3 -m unittest requirement-workflow/repair/tests/test_repair_agent.py requirement-workflow/visual-validator/tests/test_visual_qa_agent.py requirement-workflow/validator/tests/test_validation_agent.py requirement-workflow/tests/test_validate_workflow_artifacts.py
Ran 54 tests in 17.736s
OK
```

Representative V1.2 test coverage includes:

- responsive root-cause child repair
- wrong-selector retry adaptation
- stale bundle retry refresh
- layout/accessibility repair
- login UX regression preservation
- customer copy strategy
- dead-surface rollback semantics
- shortcut detection
- strategy registry coverage
- V1.1 ownership/immutability guard behavior

## Customer Benchmark Mutation Check

Before hardening digest:

```text
fileCount = 964
digest = 848dd1e2e9a0f5f191173bbc604cf9b266046239dcb70bcf4f3ecb063aa1d8a2
```

After hardening digest:

```text
fileCount = 964
digest = 848dd1e2e9a0f5f191173bbc604cf9b266046239dcb70bcf4f3ecb063aa1d8a2
```

Customer Benchmark Mutations During Hardening = 0

## Validator Quality Review

- Correctly guided fixes: YES. The prior V1.1 result made clear that build success and source edits were not enough.
- False positives found: NONE in this hardening pass.
- False negatives found: NONE in this hardening pass.
- Real feature broken while validator passed: NOT OBSERVED in this hardening pass.
- Evidence understandable enough to act on: YES for group status, target criteria counts, route, role, viewport, and actual geometry/control evidence. V1.2 improves this further by recording hypotheses and attempt history.

## Non-Goals Confirmed

- Full pet-clinic V1.2 clean benchmark: NOT RUN.
- Customer benchmark repair execution: NOT RUN.
- P8/orchestration implementation: NOT RUN.
- P1/P2/P3/P4/P5/P6 broad changes: NOT MADE.
- Manual bypass: NOT USED.
- Giant bespoke implementation prompt fallback: NOT USED.
