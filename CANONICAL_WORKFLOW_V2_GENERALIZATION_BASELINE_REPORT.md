# Canonical Workflow V2 Generalization Baseline Report

Baseline ID = canonical-workflow-v2-generalization-baseline
Baseline Status = FROZEN
Architecture = SOFT_SEMANTIC_FRONTEND_HARD_VERIFIED_BACKEND
Third-Domain Generalization Evidence = FULL_GENERALIZATION_PASS
Deterministic P4 Viability = CONTINUE
Patch-Hell Threshold Reached = NO
Agentic Materialization Required Now = NO
P7 Max Repair Rounds = 2
P8 Portable Delivery Boundary = 2.0
Legacy P1/P2/P3 Preferred For New Generation = NO
Legacy P1/P2/P3 Removed = NO
Long Benchmark Harness Required For Normal Generation = NO
Canonical Benchmark Workspace = /Users/liuchenghan/Desktop/canonical-workflow-benchmarks
Fourth-Domain Benchmark Executed = NO
Business Semantics Changed During Freeze = NO
Framework Generalization Logic Changed During Freeze = NO
Baseline Framework Hash Manifest Created = YES
Regression Registry Created = YES
Capability Boundary Document Created = YES
Short Normal Invocation Documented = YES

## Evidence

- Architecture closure: `CANONICAL_WORKFLOW_V2_ARCHITECTURE_CLOSURE_REPORT.md`
- Third-domain result: `requirement-workflow/runs/third-domain-corporate-training-certification-v2-role-nav-continuation/post-environment-recovery-result.json`
- Third-domain report: `requirement-workflow/runs/third-domain-corporate-training-certification-v2-role-nav-continuation/THIRD_DOMAIN_V2_POST_ENVIRONMENT_RECOVERY_VALIDATION_REPORT.md`
- Delivery archive: `/Users/liuchenghan/Desktop/canonical-workflow-benchmarks/corporate-training-certification-cold-start-v2/delivery.tar.gz`

## Component Versions

- Semantic Blueprint: agent 2, schema 1, workflow 2, prompt 2.
- Blueprint Validator: 2.
- Adapter: 2.
- P4: 1.10.
- P5: 1.5.
- P6: 1.2, live collector P6_BROWSER_SAMPLE_PIPELINE_V1.
- P7: 1.16.
- P8: 2.0.
- Orchestrator: 1.0.
- Shared validation contract: SEMANTIC_BLUEPRINT_VALIDATION_EXPECTATION_V3.
- Artifact validator: validate_workflow_artifacts.py, no explicit version constant.

## Regression Tiers

TIER 1 — FAST CONTRACT TESTS: Semantic Blueprint, role-integrity/shared contract, Adapter, P4, P5, P6, P7, P8, orchestrator, artifact validation, baseline verifier.

TIER 2 — INTEGRATION REGRESSION: Blueprint-to-P4 fixtures, role navigation fixture, bounded P5/P6 fixtures, P8 portable delivery fixture.

TIER 3 — GOLDEN GENERALIZATION REGRESSION: pet clinic historical lineage, equipment rental cross-domain lineage, corporate training/certification cold-start v2. These are expensive and run selectively.

## Normal Invocation

```bash
python3 requirement-workflow/tools/run_canonical_workflow_v2.py --requirements <requirements.md> --customer-output <output-dir>
```

Actual direct orchestrator CLI:

```bash
python3 requirement-workflow/orchestrator/workflow_orchestrator.py --requirements <requirements.md> --run-id <run-id> --customer-output <output-dir> --delivery-output <delivery-dir>
```

Conceptual prompt: "Use Canonical Workflow V2 to generate a Chinese demo management system from this requirements file and deliver it to this output directory."

Normal Usage Readiness = READY
Next Productization Step = STABILIZE_CANONICAL_WORKFLOW_V2_NORMAL_GENERATION_INTERFACE

## Baseline Verification

Baseline Verification Result = MATCH
Semantic Blueprint Baseline Tests = PASS
Adapter Baseline Tests = PASS
P4 Baseline Tests = PASS
P5 Baseline Tests = PASS
P6 Baseline Tests = PASS
P7 Baseline Tests = PASS
P8 Baseline Tests = PASS
Orchestrator Baseline Tests = PASS
Artifact Validation Tests = PASS
Baseline Hash Verifier Tests = PASS
Py Compile = PASS

Baseline verifier command:

```bash
python3 requirement-workflow/tools/verify_v2_baseline.py --repo /Users/liuchenghan/Desktop/canonical-business-template
```

Baseline regression command:

```bash
python3 -m unittest discover -s requirement-workflow/semantic-blueprint/tests && \
python3 -m unittest discover -s requirement-workflow/executor/tests && \
python3 -m unittest discover -s requirement-workflow/validator/tests && \
python3 -m unittest discover -s requirement-workflow/visual-validator/tests && \
python3 -m unittest discover -s requirement-workflow/repair/tests && \
python3 -m unittest discover -s requirement-workflow/delivery/tests && \
python3 -m unittest discover -s requirement-workflow/orchestrator/tests && \
python3 -m unittest discover -s requirement-workflow/tools/tests
```
