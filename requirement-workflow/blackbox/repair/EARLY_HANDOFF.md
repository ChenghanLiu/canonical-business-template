# Unified customer repair

Eligibility is canonical finding owner plus repairability, independent of stage.
CUSTOMER_CODE/CUSTOMER_UI findings default to repairable for compatibility; an
explicit repairable=false always blocks repair. FRAMEWORK, ENVIRONMENT, PROVIDER
and ACCEPTANCE_BINDING findings never become customer repairs.

The generation CLI calls generation.revalidation.continue_stage2 after independent
engineering verification. Python orchestrators using execute_stage2_generation
must call the same handoff, not terminate on an eligible Stage 2 failure. Historical
campaign scripts are frozen evidence, not mutable current production runners.

The handoff invokes repair.bounded_repair.run_bounded_repair, the existing Stage 6
loop. Early-only findings bind Stage2Revalidator with stage2.protectedPaths,
stage2.compiledGenerationPromptHash and stage2.timeoutSeconds. Protected paths must
include the frozen requirement/plan/prompt artifacts outside customer source.
Revalidation uses a fresh source-identical snapshot, native backend/frontend builds,
customer tests, local asset validation and an owned runtime with HTTP evidence and
cleanup. Only successful engineering returns FREEZE_BINDINGS_AND_RUN_STAGE3_4_5.
It never claims functional acceptance, runs generated test harnesses or grants
delivery. Later or mixed-stage findings require full RealAcceptanceRevalidator
dependencies; their existing build/runtime/Stage 3/4/5 semantics are unchanged.

A locked host ledger, .<workspace-name>-stage6-budget.json in the workspace parent,
reserves a round before every repair provider invocation. It is outside the repair
agent's writable source root. All invocations for that customer workspace share
the same maximum of two rounds, including failures and early-to-later handoffs.
Preserve this ledger with the system lineage. Do not delete it or clone source to
reset the budget. The per-call roundsExecuted and systemRepairRoundsUsed fields
are distinct. No customer repairs were performed against historical benchmarks
while implementing this contract; deterministic repair providers are test fixtures.

Runtime HTTP 500 alone is not ownership proof. Five consistent 500 observations
end probing early, with raw body hashes/previews retained; JSON timestamp changes
do not restart the window. Connection failures and 503 keep their bounded wait.
Owned service logs must tie exception evidence to source-defined stack frames or
error loggers before a 500 becomes CUSTOMER_CODE + repairable. Unproven ownership
blocks rather than requesting a speculative customer patch. Invalid host runtime
coordinates are FRAMEWORK-owned. The logs and probe context remain in the receipt.
