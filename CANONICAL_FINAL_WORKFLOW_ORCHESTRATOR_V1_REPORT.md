# CANONICAL FINAL WORKFLOW ORCHESTRATOR V1 REPORT

Orchestrator Version = 1.0
P1 Invoked By Orchestrator = YES
P2 Invoked By Orchestrator = YES
P3 Invoked By Orchestrator = YES
P4 Invoked By Orchestrator = YES
P5 Invoked By Orchestrator = YES
P6 Invoked By Orchestrator = YES
P7 Invoked By Orchestrator = NOT_REQUIRED
P8 Invoked By Orchestrator = NO
Repair Rounds Executed = 0
Max Repair Rounds = 2
Repair Budget Exhausted = NO
No-Progress Stop Triggered = NO
Initial P5 Status = REPAIR_REQUIRED
Initial P6 Status = PASS
Final P5 Status = REPAIR_REQUIRED
Final P6 Status = PASS
Original Findings = 1
Final Findings = 1
Resolved Findings = 0
Remaining Findings = 1
Upstream-Routed Blocking Groups = 2
Environment Blocks = 0
Orchestrator Customer Functional Mutations = 0
Framework Changes During Acceptance = 0
MANUAL_BYPASS = 0
Giant bespoke implementation prompt fallback count = 0
P8 Overall Status = NOT_RUN
Final Delivery Archive = NONE
Workflow Resumable = YES
Final Workflow Status = UPSTREAM_REVIEW_REQUIRED
Pipeline Execution = COMPLETE
Quality Result = UPSTREAM_REVIEW_REQUIRED
Capability Graph = dependency-aware

## Architecture

The orchestrator is a dedicated phase coordinator under `requirement-workflow/orchestrator/`. It keeps an explicit phase registry, records phase versions from the existing engines, and calls the P1-P8 CLIs through subprocess boundaries. It does not duplicate requirement compilation, mapping, planning, materialization, validation, browser QA, repair, or delivery logic.

The state machine is P1 -> P2 -> P3 -> P4 -> P5 -> P6 -> bounded P7 repair rounds with full P5/P6 revalidation -> P8 -> COMPLETE. Non-pass statuses are normalized for workflow routing while raw phase statuses remain in `workflow-result.*` and the journal.

Mutation ownership is enforced by routing: P1-P3 write internal artifacts, P4 creates the customer target, P5/P6 are read-only validators, P7 is the only customer-code repair path and only for CUSTOMER_CODE groups, P8 writes a separate delivery copy, and the orchestrator itself does not patch customer business files or phase engines during a run.

## Checkpointing

`workflow-state.yaml` is written after every major transition. `--resume` reloads it, verifies core input hashes, reuses completed phase result artifacts, and invalidates downstream phases when upstream inputs change. Environment blocks stop as resumable workflow states rather than framework failures.

## Routing

P1 clarification stops as CLARIFICATION_REQUIRED. P2/P3 failures stop before downstream execution. P4 distinguishes environment blocks from framework/materialization gate failures. P5/P6 repair handoffs are grouped by repair ownership: CUSTOMER_CODE routes to P7, upstream scopes are recorded and block delivery if unresolved, ENVIRONMENT blocks resume, and UNKNOWN is treated as upstream/manual review.

## Repair Loop

Repair rounds are bounded by `maxRepairRounds`. After every P7 invocation, the orchestrator runs full P5 and P6 revalidation in separate round directories. It records finding fingerprints by round and stops on no-progress loops or exhausted repair budget instead of infinite retrying.

## Delivery

P8 is invoked only when final P5 and P6 both pass. The workflow does not deliver known blocking validation findings, and the P8 status/archive path are propagated into the final result.

## Tests And Acceptance

Focused tests cover happy path, one and two repair rounds, exhausted budget, no-progress, upstream routing, P4 environment block, P1 clarification, P2/P3 failure, P8 failure, resume, invalidation, no direct customer mutation, no giant fallback, and manual bypass counters. Pet-clinic acceptance artifacts, if executed, live under the configured run directory and preserve resumability.
