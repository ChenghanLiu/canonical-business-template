# Canonical P7 Repair Agent V1.6

P7 consumes structured P5/P6 repair handoffs and applies only bounded, authorized `CUSTOMER_CODE` repairs. It does not infer repair work from Markdown when machine-readable handoff exists, does not patch upstream framework/planning/mapping/requirement defects downstream, and does not declare findings resolved.

## Boundaries

P5/P6 detect and hand off findings. P7 repairs only eligible customer-code groups. P8/delivery and final orchestration are outside this phase.

P7 result `PASS` means every authorized group was kept as pending full revalidation. It does not mean P5 or P6 now pass. `revalidation-handoff.yaml` records which validators should run later.

## V1.6 Live P6 BrowserSample Invocation

P7 V1.6 preserves the V1.1 transactional guard, V1.2 strategy registry, V1.3 validator-fidelity policy, V1.4 fresh post-patch semantics, and V1.5 full-fidelity requirement. It closes the V1.5 plumbing gap by invoking P6's authoritative `collect_live_browser_sample(...)` interface during repair attempts.

The execution path is:

`PATCH ATTEMPT -> LOCAL SAFETY -> P6 LIVE BROWSERSAMPLE COLLECTOR -> P6 SINGLE-CHECK REPLAY -> KEEP / RETRY / ROLLBACK`

P7 does not duplicate browser launch, auth, navigation, readiness, DOM, geometry, console, or network sampling logic. Collector failures such as missing base URL, missing account, browser unavailable, login/route/readiness/capture failure, stale sample metadata, and source-compatibility diagnostic evidence block KEEP.

Each repair result records:

- `liveBrowserSampleCollectorInvocations`
- `liveBrowserSampleCollectorSuccesses`
- `liveBrowserSampleCollectorFailures`
- `fullFidelitySamplesCollected`
- `fullFidelitySampleCollectionFailures`
- `singleChecksExecutedFromFullFidelitySamples`

## V1.5 Full-Fidelity P6 BrowserSample Replay

P7 V1.5 preserves the V1.1 transactional guard, V1.2 strategy registry, V1.3 validator-fidelity policy, and V1.4 fresh post-patch semantics. It hardens the P6/P7 interface: exact single-check replay may only keep a repair when the evidence is collected or normalized through P6's BrowserSample pipeline.

`CURRENT_RUNTIME_SOURCE_COMPATIBILITY` samples are retained only as diagnostics. They are rejected as KEEP evidence because they are source-derived compatibility predictions, not browser geometry/DOM observations from the served customer runtime.

Each exact replay result records:

- `sampleCollector`
- `sampleIds`
- `sampleMetadata`

Each repair result records:

- `fullFidelitySamplesCollected`
- `singleChecksExecutedFromFullFidelitySamples`
- `sampleCollectionFailures`

## V1.4 Fresh Validator Replay Evidence

P7 V1.4 preserves the V1.1 transactional guard, V1.2 strategy registry, and V1.3 validator-fidelity policy. It changes replay evidence semantics:

`ORIGINAL P6 FINDING -> ORIGINAL CHECK CONTEXT -> PATCH -> FRESH CURRENT-RUNTIME EVIDENCE CAPTURE -> P6 SINGLE-CHECK REPLAY -> KEEP / RETRY / ROLLBACK`

`--replay-browser-evidence-file` is historical baseline context only. It is never accepted as post-patch actual evidence. Fresh replay must come from current-attempt capture or `--fresh-replay-evidence-file`, and supplied fresh evidence is rejected if it does not match the current repair group, attempt, and patch hash.

Each repair plan group adds:

- `freshEvidenceCapturePlan`
- `runtimeRefreshPlan`
- `assetFreshnessPlan`

Each repair result group records:

- `freshEvidenceCaptureResult`

Fresh capture failures, stale runtime bundles, stale replay evidence, role/route/viewport mismatches, and not-replayable checks block KEEP. P7 does not fall back to historical evidence after a fresh capture failure.

## V1.3 Validator-Derived Local Effectiveness

P7 V1.3 preserves the V1.1 transactional guard and V1.2 strategy registry, then hardens local effectiveness verification:

`ORIGINAL P6 FINDING -> ORIGINAL CHECK CONTEXT -> PATCH -> P6 SINGLE-CHECK REPLAY -> KEEP / RETRY / ROLLBACK`

When an original P6 finding exposes a replayable `checkId` and role/route/viewport context, P7 uses P6's registry check instead of inventing a weaker source proxy. Replay fidelity is recorded as:

- `EXACT_CHECK_REPLAY`
- `SEMANTICALLY_EQUIVALENT_CHECK`
- `APPROXIMATE_LOCAL_CHECK`
- `NOT_REPLAYABLE`

Each repair plan group adds:

- `validatorCheckContexts`
- `validationFidelityPlan`
- `requiredReplayChecks`

Each repair result group adds:

- `validatorReplayChecks`
- `validationFidelity`
- `keepEligibility`

Approximate local checks remain fallback evidence only. They do not override a failed exact replay.

## V1.2 Strategy-Hardened Transactional Acceptance

P7 V1.2 preserves the V1.1 transactional guard and adds root-cause-guided bounded retries. Each customer-code repair group is still a transaction:

`SNAPSHOT -> HYPOTHESIZE -> PATCH ATTEMPT -> BUILD/LOCAL CHECK -> FINDING-SPECIFIC CHECK -> REGRESSION GUARD -> KEEP or REVISE HYPOTHESIS -> RETRY or ROLLBACK`

Build success is a safety gate only. It is not proof that a visual/browser finding was repaired. Failed target checks are classified using a controlled failure taxonomy and may trigger a materially different retry. Identical failed retries are rejected.

Each repair plan group includes:

- `impactAnalysis`
- `successCriteria`
- `regressionGuardPlan`
- `repairStrategy`
- `rootCauseHypotheses`
- `strategyConfidence`
- `attemptBudget`
- `snapshot`

Each repair result group records:

- `initialHypothesis` / `finalHypothesis`
- `attemptHistory`
- `failureReasons`
- `buildSafetyPassed`
- `targetCriteriaPassed` / `targetCriteriaFailed`
- `regressionChecksPassed` / `regressionChecksFailed`
- `effectivenessProjection`
- `keepDecision`
- `finalDecision`
- `provisionalEffectiveness`

The strategy registry covers:

- `LAYOUT_REPAIR`
- `RESPONSIVE_REPAIR`
- `MEDIA_PRESENTATION_REPAIR`
- `CUSTOMER_COPY_REPAIR`
- `LOGIN_UX_REPAIR`
- `SURFACE_POLICY_REPAIR`
- `CHART_RENDERING_REPAIR`
- `ROUTE_REPAIR`
- `UI_WIRING_REPAIR`

Controlled group outcomes are:

- `KEPT_PENDING_FULL_REVALIDATION`
- `ROLLED_BACK_INEFFECTIVE`
- `ROLLED_BACK_REGRESSION`
- `FAILED_EXECUTION`
- `ROUTED_UPSTREAM`
- `BLOCKED_ENVIRONMENT`

Only kept groups contribute to `revalidation-handoff.yaml` `repairedGroups` and `affectedFindings`. Rolled-back findings remain listed as `unrepairedFindings`.

## Ownership Gate

Only `repairScope: CUSTOMER_CODE` may be patched automatically.

Other scopes are routed:

- `P4_FRAMEWORK`: upstream P4/framework
- `P3_PLAN`: upstream P3 planning
- `P2_MAPPING`: upstream P2 mapping
- `P1_REQUIREMENT`: upstream requirement clarification
- `ENVIRONMENT`: blocked/environment
- `UNKNOWN`: manual diagnosis

## Safety

P7 writes only:

- customer files explicitly allowed by the repair group plan
- the P7 output directory

P7 guards canonical framework hashes and upstream machine artifacts before/after execution. It records disk, Docker, and git preflight metadata and never performs automatic cleanup.

## Outputs

P7 writes:

- `repair-plan.yaml`
- `repair-plan.json`
- `repair-journal.yaml`
- `repair-journal.json`
- `repair-result.yaml`
- `repair-result.json`
- `revalidation-handoff.yaml`
- `revalidation-handoff.json`

## CLI

```bash
python3 requirement-workflow/repair/repair_agent.py \
  --project /path/to/customer \
  --p1-dir requirement-workflow/runs/example/p1 \
  --p2-dir requirement-workflow/runs/example/p2 \
  --p3-dir requirement-workflow/runs/example/p3 \
  --p4-dir requirement-workflow/runs/example/p4 \
  --p5-result requirement-workflow/runs/example/p5/validation-result.yaml \
  --p5-handoff requirement-workflow/runs/example/p5/repair-handoff.yaml \
  --p6-result requirement-workflow/runs/example/p6/visual-validation-result.yaml \
  --p6-handoff requirement-workflow/runs/example/p6/repair-handoff.yaml \
  --replay-browser-evidence-file requirement-workflow/runs/example/p6/browser-evidence.json \
  --fresh-replay-evidence-file requirement-workflow/runs/example/p7/fresh-browser-evidence.json \
  --base-url http://localhost:8094 \
  --output-dir requirement-workflow/runs/example/p7-v1-repair \
  --json
```
