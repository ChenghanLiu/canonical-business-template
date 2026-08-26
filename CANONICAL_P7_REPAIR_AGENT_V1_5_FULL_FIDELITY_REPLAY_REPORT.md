# Canonical P7 Repair Agent V1.5 Full-Fidelity Replay Report

## Scope

This pass hardened the P6/P7 interface only. It did not run the final P7 V1.5 clean benchmark, did not implement P8/orchestration, did not modify the pet-clinic customer benchmark functional source, and did not add new repair strategies or attempt budget.

## Root Cause

The P7 V1.4 clean benchmark failed because P7 local replay could mark `P6-RG-004` as repaired using `CURRENT_RUNTIME_SOURCE_COMPATIBILITY` evidence. That evidence was synthesized from source markers in `repair_agent.py`, while full P6 used browser-captured `/admin` mobile geometry. The local sample predicted no overflow, but full P6 still measured `documentScrollWidth` greater than `clientWidth` for the RECEPTION and ADMIN `/admin` 390x844 samples.

## V1.5 Change

P7 exact single-check replay now requires evidence collected or normalized through the P6 BrowserSample pipeline. Source compatibility samples remain available as diagnostics, but they return `FULL_FIDELITY_SAMPLE_REQUIRED` and cannot justify `KEPT_PENDING_FULL_REVALIDATION`.

P6 single-check replay now normalizes evidence through the same BrowserSample path used by full P6 and returns sample metadata:

- `sampleCollector`
- `sampleIds`
- `sampleMetadata`

P7 result summaries now expose:

- `fullFidelitySamplesCollected`
- `singleChecksExecutedFromFullFidelitySamples`
- `sampleCollectionFailures`

## Divergence Artifact

Machine-readable divergence analysis was added at:

`requirement-workflow/runs/pet-clinic-materialization-v1/p7-v1.5-full-fidelity-replay-hardening/p7-v1.5-v1.4-replay-divergence-analysis.yaml`

The artifact records the P6-RG-004 local replay pipeline, full P6 browser pipeline, material differences, first material divergence, verdict impact, and confidence.

## Files Changed

- `requirement-workflow/visual-validator/visual_qa_agent.py`
- `requirement-workflow/visual-validator/tests/test_visual_qa_agent.py`
- `requirement-workflow/repair/repair_agent.py`
- `requirement-workflow/repair/tests/test_repair_agent.py`
- `requirement-workflow/repair/README.md`
- `requirement-workflow/README.md`
- `requirement-workflow/schemas/p7-repair-plan.schema.yaml`
- `requirement-workflow/schemas/p7-repair-result.schema.yaml`
- `requirement-workflow/runs/pet-clinic-materialization-v1/p7-v1.5-full-fidelity-replay-hardening/p7-v1.5-v1.4-replay-divergence-analysis.yaml`

## Preservation

- P7 V1.1 transactional safety preserved.
- P7 V1.2 strategy registry and bounded retries preserved.
- P7 V1.3 validator-derived effectiveness policy preserved.
- P7 V1.4 fresh post-patch evidence semantics preserved.
- P6 check logic and full-P6 semantics were not weakened.
- Customer benchmark functional source was not modified.
- No final P7 V1.5 clean benchmark was run.

## Validation

Focused unit tests were run for P6 visual validation and P7 repair behavior. The updated tests cover:

- single-check replay metadata from the P6 BrowserSample pipeline
- agreement between full P6 overflow detection and single-check replay for fail/pass samples
- rejection of `CURRENT_RUNTIME_SOURCE_COMPATIBILITY` evidence as exact replay KEEP evidence

Commands run:

- `python3 -m unittest requirement-workflow/visual-validator/tests/test_visual_qa_agent.py requirement-workflow/repair/tests/test_repair_agent.py` -> `Ran 41 tests`, `OK`
- `python3 -m unittest requirement-workflow/repair/tests/test_repair_agent.py requirement-workflow/visual-validator/tests/test_visual_qa_agent.py requirement-workflow/validator/tests/test_validation_agent.py requirement-workflow/tests/test_validate_workflow_artifacts.py` -> `Ran 66 tests`, `OK`
- `python3 -m py_compile requirement-workflow/visual-validator/visual_qa_agent.py requirement-workflow/repair/repair_agent.py` -> `OK`
