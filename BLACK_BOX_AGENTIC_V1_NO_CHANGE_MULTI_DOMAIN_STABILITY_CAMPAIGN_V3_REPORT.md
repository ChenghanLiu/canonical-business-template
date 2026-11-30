# Black-Box Agentic V1 No-Change Multi-Domain Stability Campaign V3

Campaign `no-change-multi-domain-stability-campaign-v3-20260907T120000Z` completed with three fresh systems and no framework changes during measurement.

1. All three systems reached generation: NO, `1/3`.
2. Systems reaching business acceptance: `0/3`.
3. Systems fully passed: `0/3`.
4. Stage-2 customer repair worked when needed: NOT TESTED; no CUSTOMER+REPAIRABLE finding occurred.
5. Stable hooks eliminated selector-guessing blockers: YES for the one generated system; 33/33 hooks materialized and 0 model-inferred primary selectors.
6. Framework source changed: NO.
7. Acceptance truth mutated: NO.
8. Passing apps delivered and fresh-restored: `0/3`.
9. Stability classification: `PROMISING_BUT_UNSTABLE`.
10. Controlled customer demos: `NO_GO_CONTINUE_STABILIZATION`.

| System | Domain | Language | Requirements | Obligations | Stage 2 First Shot | First-Pass Acceptance | Stage 2 Repairs | Later Repairs | Total Repairs | Final Acceptance | Delivery | Restore | Final Status | Total Time |
|---|---|---|---:|---:|---|---|---:|---:|---:|---|---|---|---|
| S1 | 社区共享空间与设施预约管理系统 | 简体中文 | 30 | 63 | BLOCKED_ENVIRONMENT | NOT_REACHED | 0 | 0 | 0 | NOT_REACHED | NOT_REACHED | NOT_REACHED | BLOCKED_ENVIRONMENT | 588s generation |
| S2 | Department Supply Request and Fulfillment System | English | 30 | NOT_REACHED | NOT_REACHED | NOT_REACHED | 0 | 0 | 0 | NOT_REACHED | NOT_REACHED | NOT_REACHED | BLOCKED_PROVIDER | 299s resolution |
| S3 | 园区设备报修与工单处理系统 | 简体中文 | 30 | NOT_REACHED | NOT_REACHED | NOT_REACHED | 0 | 0 | 0 | NOT_REACHED | NOT_REACHED | NOT_REACHED | BLOCKED_PROVIDER | 432s resolution |

## Required Metrics

Systems Attempted = 3  
Systems Reaching Whole-App Generation = 1/3  
Systems Reaching Stage 2 = 1/3  
Systems Reaching Business Acceptance = 0/3  
Systems Fully Passed = 0/3  
Systems Requiring Stage 6 = 0  
Systems Fully Recovered By Stage 6 = 0  
Framework Blockers = 0  
Acceptance Binding Blockers = 0  
Environment/Provider Blockers = 3  
Portable Delivery + Fresh Restore = 0/3

Stable Hooks Assigned = 33  
Stable Hooks Materialized = 33  
Missing Required Hook Findings = 0  
Wrong Binding Hook Findings = 0  
Model-Inferred Primary Selectors Used For Hook-Covered Obligations = 0  
Stable Hook Selector Failure Recurrence = NO

Canonical File/Stdout Conflict Recurrence = NO  
Ambiguity Blocking Recurrence = NO  
Early CUSTOMER Failure Unable To Reach Stage 6 Recurrence = NO  
Logged-Out Session Reuse Recurrence = NOT_REACHED  
Runtime URL Drift Recurrence = NOT_REACHED  
Validation Workspace Inference Recurrence = NO  
Side-Effect Evidence Serialization Recurrence = NO  
Reset Failure Ownership Loss Recurrence = NOT_REACHED

Autonomous Assumptions = 19 (S1; S2/S3 did not reach freeze)  
Ambiguity Production Blocks = 0  
HUMAN_REQUIRED Due To Ambiguity = 0

## Per-System Output

System ID = S1; Domain = 社区共享空间与设施预约管理系统; Language = 简体中文; Raw Requirements = 30; Frozen Assumptions = 19; Frozen Obligations = 63; Hook-Applicable Obligations = 33; Stable Hooks Assigned = 33; Stable Hooks Materialized First Shot = 33; Missing Hook Findings = 0; Binding Hook Mismatches = 0; Stage 1 = PASS; Whole-App Generation = PASS; Stage 2 First Shot = BLOCKED; Stage 2 CUSTOMER Findings = 0; Stage 2 Repair Rounds = 0; Binding Readiness = NOT_REACHED; Stage 3 = NOT_REACHED; Stage 4 = NOT_REACHED; Stage 5 = NOT_REACHED; First-Pass Required Acceptance = NOT_REACHED; Initial Customer Findings = 0; Later Acceptance Repair Rounds = 0; Total Repair Rounds = 0; Final Required Acceptance = NOT_REACHED; Portable Delivery = NOT_REACHED; Fresh Restore = NOT_REACHED; Final Status = BLOCKED_ENVIRONMENT.

System ID = S2; Domain = Department Supply Request and Fulfillment System; Language = English; Raw Requirements = 30; Frozen Assumptions = NOT_REACHED; Frozen Obligations = NOT_REACHED; Hook-Applicable Obligations = NOT_REACHED; Stable Hooks Assigned = NOT_REACHED; Stable Hooks Materialized First Shot = NOT_REACHED; Missing Hook Findings = NOT_REACHED; Binding Hook Mismatches = NOT_REACHED; Stage 1 = BLOCKED; Whole-App Generation = NOT_REACHED; Stage 2 First Shot = NOT_REACHED; Stage 2 CUSTOMER Findings = 0; Stage 2 Repair Rounds = 0; Binding Readiness = NOT_REACHED; Stage 3 = NOT_REACHED; Stage 4 = NOT_REACHED; Stage 5 = NOT_REACHED; First-Pass Required Acceptance = NOT_REACHED; Initial Customer Findings = 0; Later Acceptance Repair Rounds = 0; Total Repair Rounds = 0; Final Required Acceptance = NOT_REACHED; Portable Delivery = NOT_REACHED; Fresh Restore = NOT_REACHED; Final Status = BLOCKED_PROVIDER.

System ID = S3; Domain = 园区设备报修与工单处理系统; Language = 简体中文; Raw Requirements = 30; Frozen Assumptions = NOT_REACHED; Frozen Obligations = NOT_REACHED; Hook-Applicable Obligations = NOT_REACHED; Stable Hooks Assigned = NOT_REACHED; Stable Hooks Materialized First Shot = NOT_REACHED; Missing Hook Findings = NOT_REACHED; Binding Hook Mismatches = NOT_REACHED; Stage 1 = BLOCKED; Whole-App Generation = NOT_REACHED; Stage 2 First Shot = NOT_REACHED; Stage 2 CUSTOMER Findings = 0; Stage 2 Repair Rounds = 0; Binding Readiness = NOT_REACHED; Stage 3 = NOT_REACHED; Stage 4 = NOT_REACHED; Stage 5 = NOT_REACHED; First-Pass Required Acceptance = NOT_REACHED; Initial Customer Findings = 0; Later Acceptance Repair Rounds = 0; Total Repair Rounds = 0; Final Required Acceptance = NOT_REACHED; Portable Delivery = NOT_REACHED; Fresh Restore = NOT_REACHED; Final Status = BLOCKED_PROVIDER.

## Health and Integrity

Managed preflight and post-S3 final health: 529 passed, 1 existing opt-in skip. Maven test/package, frontend build, Python/Node syntax, `git diff --check`, and `git fsck --full`: PASS. The default Python 3.6 invocation was separately observed to be incompatible with the suite and was not used as campaign evidence. V3-owned runtime processes and containers: none remain. Framework baseline, after S1, after S2, after S3, and final hash all match `371d09a6ec285011d4320c63160c3fcaaebc77360838c6bd98bfcf38cadee351`. Final health evidence is in `requirement-workflow/runs/no-change-multi-domain-stability-campaign-v3-20260907T120000Z/v3-final-health/verification-result.json`.

## Answers

The stable semantic hook model eliminated model-driven primary selector guessing for the generated S1 system, but the campaign did not reach browser acceptance because environment asset acquisition blocked Stage 2. S2 and S3 exposed provider semantic-observation failures before generation; these are preserved as V3 measurement evidence and were not fixed during the frozen campaign. A human-reviewed normal requirements document was not autonomously converted to a validated portable demo across this sample: `NO` on this evidence.

Primary remaining bottleneck: `ENVIRONMENT_RESILIENCE`.

Campaign = NO_CHANGE_MULTI_DOMAIN_STABILITY_CAMPAIGN_V3_WITH_STABLE_HOOKS  
Campaign Execution Complete = YES  
Systems Attempted = 3  
Systems Fully Passed = 0/3  
Framework Functional Changes During V3 = 0  
Framework Hash Stable = YES  
Ambiguity Production Blocks = 0  
Stage 2 CUSTOMER+REPAIRABLE Can Reach Stage 6 = YES  
Stage 2 Customer Failure Incorrectly Hard-Stopped = NO  
Stable Hook Selector Model Used = YES  
Model-Inferred Primary Selectors For Hook-Covered Obligations = 0  
Acceptance Binding Blockers = 0  
Framework Blockers = 0  
Systems Requiring Stage 6 = 0  
Systems Fully Recovered By Stage 6 = 0  
Portable Delivery + Fresh Restore = 0/3

Stable Hook Selector Failure Recurrence = NO  
Canonical File/Stdout Conflict Recurrence = NO  
Ambiguity Blocking Recurrence = NO  
Early CUSTOMER Failure Unable To Reach Stage 6 Recurrence = NO  
Logged-Out Session Reuse Recurrence = NOT_REACHED  
Runtime URL Drift Recurrence = NOT_REACHED  
Validation Workspace Inference Recurrence = NO  
Side-Effect Evidence Serialization Recurrence = NO  
Reset Failure Ownership Loss Recurrence = NOT_REACHED  
Stability Classification = PROMISING_BUT_UNSTABLE  
Controlled Customer Demo Recommendation = NO_GO_CONTINUE_STABILIZATION  
Next Primary Bottleneck = ENVIRONMENT_RESILIENCE

NO-CHANGE MULTI-DOMAIN STABILITY CAMPAIGN V3 WITH STABLE HOOKS COMPLETE
