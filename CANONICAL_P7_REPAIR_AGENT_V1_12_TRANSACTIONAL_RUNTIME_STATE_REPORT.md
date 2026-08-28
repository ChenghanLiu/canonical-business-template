# Canonical P7 Repair Agent V1.12 Transactional Runtime State Report

## Scope

P7 Repair Agent V1.12 hardens P7 repair attempt terminal outcomes so source state, frontend dist state, and served runtime state are treated as one transaction boundary.

This pass modified only P7 repair agent code, P7 focused tests, and P7 V1.12 hardening documentation/artifacts.

P7 Version = 1.12
P6 V1.1 Modified = NO
Orchestrator V1.0 Modified = NO
P8 V1.0 Modified = NO
Customer Functional Source Changes During Hardening = 0
Proven Element Plus Strategy Semantics Changed = NO
Runtime Freshness Hardening = SOURCE_DIST_RUNTIME_TRANSACTIONAL

## V1.11 Defect

The V1.11 agent could roll customer source files back after a rejected attempt while leaving frontend dist and served runtime assets at a different revision. This created a false lineage where final source hashes showed rollback but browser/runtime evidence still represented a patched bundle.

Authoritative diagnosis:

`requirement-workflow/runs/pet-clinic-final-p7-v1.11-acceptance/p7-v1.11-success-failure-differential-analysis/`

## V1.12 Behavior

Each attempted CUSTOMER_CODE repair now records a transaction identity with:

- baseline source hash identity
- baseline dist and served asset identity
- commit or rollback action
- restored source hash identity
- rollback build result
- deployment-model-aware runtime refresh result
- final dist and served asset identity
- transaction consistency status

Rollback is only considered complete when:

- the source snapshot matches the expected restored hashes
- the restored frontend build succeeds or is explicitly skipped in test mode
- bounded runtime refresh succeeds when available
- dist and served asset identities match when verification is possible

If the agent detects source restore drift, dist/runtime drift, rollback build failure, or rollback deploy failure, it reports a hard transaction failure instead of proceeding as if the group was cleanly rolled back.

## Compatibility

P7 focused tests include V1.12 fixtures for:

- rollback redeploy restoring baseline runtime identity
- failed later group rolling back to the latest committed source state
- failed attempt runtime state being cleared before the next attempt
- dist/served runtime drift being detected after rollback refresh

The implementation does not change repair intelligence, Element Plus repair strategy semantics, P6 evidence semantics, repair budgets, or orchestrator contracts.
