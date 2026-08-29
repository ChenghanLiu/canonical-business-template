# Canonical P1 Action-vs-data-field Classification Report

## Summary

P1 hardening is complete. The original cross-domain benchmark failure was caused by `- 负责人` in a maintenance-record field list triggering actor-ownership clarification through whole-text keyword matching, even though P1 did not extract a critical action or actor from that line.

This change keeps the fix inside P1. It does not add equipment-rental-specific logic, does not modify raw requirements, does not modify customer functional source, does not run P2+, and does not rerun the full benchmark.

## Required Exact Lines

```text
Original Benchmark Failure Owner = P1
Original Benchmark Trigger = - 负责人
Original Trigger Was Classified Critical Action = NO
Original Trigger Had Extracted Actor = NO
Primary Root Cause = ACTION_OUTCOME_CLASSIFICATION_GAP
Architectural Owner = P1_ACTION_CLASSIFIER
Equipment-Rental-Specific Rule Added = NO
Whole Raw Text Keyword Match Can Directly Trigger Actor Clarification = NO
Actor Clarification Requires Classified Critical Action = YES
Data Field Can Trigger Actor Clarification By Keyword Alone = NO
负责人 Data-Field Regression Fixture = PASS
English Owner Data-Field Regression Fixture = PASS
True Missing-Actor Critical Action Still Clarifies = PASS
Explicit Chinese Actor Extraction Preserved = PASS
System Action Requires Human Actor Clarification = NO
State/Outcome Requires Independent Human Actor By Default = NO
Pet-Clinic P1 Regression = PASS
Equipment Rental P1-Only Replay Executed = YES
Equipment Rental P1-Only Replay Status = PASS
Original 负责人 False Clarification Still Present = NO
P2 Or Later Phases Executed = NO
Full Cross-Domain Benchmark Rerun = NO
Raw Requirements Modified = NO
Customer Functional Source Changes = 0
```

## Original Failure

| Evidence | Value |
| --- | --- |
| Failure owner | P1 |
| Trigger | `- 负责人` |
| Context | `核心业务模块 / E. 维修与保养 / 维修记录至少包含：` |
| Original P1 clarification | `Which actor owns the referenced critical action?` |
| Trigger classified as critical action originally | NO |
| Trigger had extracted actor originally | NO |
| Primary root cause | ACTION_OUTCOME_CLASSIFICATION_GAP |
| Architectural owner | P1_ACTION_CLASSIFIER |

## Fix Implemented

`requirement-workflow/compiler/models.py` now classifies structured requirement units before actor clarification. Actor clarification is emitted only when a unit is classified as `HUMAN_ACTION`, is critical or explicitly ambiguous, and has no same-line or section-context actor.

Data-field contexts such as `维修记录至少包含：` and `Maintenance record includes:` keep contiguous bullet items as data/display fields. System/display lines and state/outcome lines are classified before human-action checks.

Clarification provenance now records `requirementId`, `sourceText`, `semanticType`, `criticalAction`, `actorResolutionStatus`, and `reason` on unresolved actor-ownership items.

## Regression Fixture Evidence

| Fixture | Expected | Actual |
| --- | --- | --- |
| `chinese-data-field-owner.md` | PASS, no clarification from `负责人` | PASS, unresolved 0 |
| `english-data-field-owner.md` | PASS, no clarification from `Owner` | PASS, unresolved 0 |
| `missing-actor-critical-action.md` | MANUAL_REVIEW_REQUIRED | MANUAL_REVIEW_REQUIRED, unresolved 1 |
| `chinese-structured-actions.md` | PASS, customer/operator/admin ownership preserved | PASS, unresolved 0 |
| `mixed-data-field-and-action.md` | Field ignored, missing actor action clarifies | MANUAL_REVIEW_REQUIRED, unresolved 1 |

## Validation

| Check | Result |
| --- | --- |
| P1 focused tests | PASS, 25 tests |
| `py_compile` | PASS |
| Orchestrator compatibility tests | PASS, 14 tests |
| Shared artifact validation tests | PASS, 12 tests |
| Pet-clinic P1 regression | PASS, unresolved 0 |
| Equipment-rental P1-only replay | PASS, unresolved 0 |

## Equipment-rental P1-only Replay

The bounded P1-only replay used the same original equipment-rental raw requirements and stopped after P1. It returned `PASS` with zero unresolved items. The original `负责人` false clarification is not present.

## Changed Files

- `requirement-workflow/compiler/models.py`
- `requirement-workflow/compiler/tests/test_requirement_compiler.py`
- `requirement-workflow/compiler/README.md`
- `requirement-workflow/compiler/fixtures/inputs/chinese-data-field-owner.md`
- `requirement-workflow/compiler/fixtures/inputs/english-data-field-owner.md`
- `requirement-workflow/compiler/fixtures/inputs/missing-actor-critical-action.md`
- `requirement-workflow/compiler/fixtures/inputs/chinese-structured-actions.md`
- `requirement-workflow/compiler/fixtures/inputs/mixed-data-field-and-action.md`
- `CANONICAL_P1_ACTION_VS_DATA_FIELD_CLASSIFICATION_REPORT.md`

## Next Step

RESTART_CN_EQUIPMENT_RENTAL_GENERALIZATION_BENCHMARK_FROM_RAW_REQUIREMENTS

## Final Verdict

CANONICAL P1 ACTION-VS-DATA-FIELD CLASSIFICATION HARDENING COMPLETE
