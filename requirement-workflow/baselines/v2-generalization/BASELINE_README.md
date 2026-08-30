# Canonical Workflow V2 Generalization Baseline

Baseline ID = canonical-workflow-v2-generalization-baseline
Baseline Status = FROZEN
Architecture = SOFT_SEMANTIC_FRONTEND_HARD_VERIFIED_BACKEND

This directory freezes the executable framework hash manifest, machine-readable baseline manifest, and regression registry for Canonical Workflow V2. It distinguishes the FROZEN_BASELINE from the CURRENT_WORKTREE; future executable changes should report BASELINE_DIVERGED until an explicit baseline promotion is performed.

## Verify

```bash
python3 requirement-workflow/tools/verify_v2_baseline.py --repo /Users/liuchenghan/Desktop/canonical-business-template
```

## Normal Invocation

```bash
python3 requirement-workflow/tools/run_canonical_workflow_v2.py --requirements <requirements.md> --customer-output <output-dir>
```

Direct orchestrator CLI, using actual arguments:

```bash
python3 requirement-workflow/orchestrator/workflow_orchestrator.py --requirements <requirements.md> --run-id <run-id> --customer-output <output-dir> --delivery-output <delivery-dir>
```

Conversationally: "Use Canonical Workflow V2 to generate a Chinese demo management system from this requirements file and deliver it to this output directory."

Long Benchmark Harness Required For Normal Generation = NO
Canonical Benchmark Workspace = /Users/liuchenghan/Desktop/canonical-workflow-benchmarks

## Tooling Revision 1

Tooling Revision ID = v2-generalization-baseline-tooling-revision-1
Business/Generalization Semantics Changed = NO

This revision records the normal generation interface and corrects hash scope so IDE metadata such as `.idea/` is not treated as executable framework code. The baseline ID remains `canonical-workflow-v2-generalization-baseline`; the semantic architecture is unchanged.

Normal Generation Interface V1:

```bash
python3 requirement-workflow/tools/run_canonical_workflow_v2.py --requirements <requirements.md> --name <display-name>
```
