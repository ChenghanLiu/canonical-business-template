# Final Workflow Orchestrator V1.0

The orchestrator coordinates the existing P1-P8 phase engines:

```bash
python3 requirement-workflow/orchestrator/workflow_orchestrator.py \
  --requirements requirement-workflow/runs/pet-clinic-materialization-v1-raw-requirements.md \
  --run-id pet-clinic-orchestrated-v1 \
  --customer-output /Users/liuchenghan/Desktop/pet-clinic-orchestrated-v1 \
  --delivery-output /Users/liuchenghan/Desktop/pet-clinic-orchestrated-delivery-v1
```

It owns routing, checkpointing, bounded repair rounds, workflow state, and final
delivery eligibility. It does not implement requirement compilation, mapping,
planning, materialization, validation, browser QA, repair, or delivery itself.

## Resume

```bash
python3 requirement-workflow/orchestrator/workflow_orchestrator.py \
  --requirements <raw-requirements.md> \
  --run-id <run-id> \
  --customer-output <customer-project> \
  --delivery-output <delivery-project> \
  --resume
```

Resume reloads `workflow-state.yaml`, reuses completed phase result artifacts,
and invalidates downstream checkpoints when the raw requirements hash changes.

## Outputs

Run-scoped orchestrator files live under:

```text
requirement-workflow/runs/<run-id>/orchestrator/
  workflow-plan.yaml
  workflow-state.yaml
  workflow-journal.yaml
  workflow-result.yaml
  workflow-result.json
  phase-logs/
```

The top-level summary report is:

```text
CANONICAL_FINAL_WORKFLOW_ORCHESTRATOR_V1_REPORT.md
```
