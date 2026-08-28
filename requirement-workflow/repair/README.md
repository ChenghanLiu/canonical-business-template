# Canonical P7 Repair Agent V1.16

P7 consumes structured P5/P6 repair handoffs and applies only bounded, authorized `CUSTOMER_CODE` repairs. It does not infer repair work from Markdown when machine-readable handoff exists, does not patch upstream framework/planning/mapping/requirement defects downstream, and does not declare findings resolved.

## Boundaries

P5/P6 detect and hand off findings. P7 repairs only eligible customer-code groups. P8/delivery and final orchestration are outside this phase.

P7 result `PASS` means every authorized group was kept as pending full revalidation. It does not mean P5 or P6 now pass. `revalidation-handoff.yaml` records which validators should run later.

## V1.16 Target-Specific Verification Evidence

P7 V1.16 preserves V1.15 SearchInput, Element Plus select, and upload repair mechanics, but hardens the evidence used to decide whether an individual accessibility repair can be kept.

For `P6-ACCESSIBILITY-BASIC`, P7 now records both:

- `overallCheckStatus`: the broad P6 check/page result
- `targetStatus`: the repaired logical control's current P6-equivalent accessible-name result

This distinction matters when two sibling controls on the same route share one broad P6 accessibility check. A Search repair can be kept when the exact Search target is present and passes P6 accessible-name semantics even if the Select sibling still fails the overall check. The sibling failure remains open for full P6 revalidation and later repair; target-specific PASS does not close unrelated findings.

The V1.16 KEEP gate is:

`FUNCTIONAL SOURCE PATCH -> BUILD PASS -> RUNTIME FRESHNESS FRESH -> EXACT TARGET FOUND -> P6-EQUIVALENT TARGET SEMANTICS PASS -> REGRESSION GUARD PASS -> KEEP`

P7 does not treat absence from `missingControlNames` as PASS. Exact target evidence must establish presence and current semantics. `TARGET_NOT_FOUND`, `TARGET_AMBIGUOUS`, `CONTEXT_MISMATCH`, and `EVIDENCE_UNAVAILABLE` all fail closed.

## V1.15 Customer-Shape Exact-DOM Strategies

P7 V1.15 integrates customer-shape, ownership-scoped exact-DOM accessible-name strategies for SearchInput-like Element Plus input wrappers and FilterBar-like Element Plus select controls. It preserves V1.14 infrastructure semantics and keeps generic declarative Element Plus proof entries as context-constrained knowledge rather than as authorization for customer-shape repairs that require exact native target mutation.

## V1.14 Docker Running Image Observer

P7 V1.14 preserves the V1.13 Docker-internal runtime identity model and hardens only the running image observer. Structured machine parsing no longer consumes `run_command()`'s bounded human-readable `outputTail`; it uses a complete, focused `docker inspect --format` JSON projection containing container `.Image`, `.Config.Image`, and Compose identity labels.

Container `.Image` is the primary immutable running image identity. `.Config.Image` remains a mutable image reference/name and is recorded as context, not as the authoritative image ID. Empty, missing, malformed, or command-failed observer output is classified as `UNVERIFIABLE` and still fails closed; it is not reported as a genuine `RUNNING_IMAGE_MISMATCH` unless a non-empty observed `.Image` differs from the intended image after `sha256:` normalization.

## V1.13 Docker-Internal Build Runtime Identity

P7 V1.13 preserves the V1.12 transactional rollback/commit guard while fixing the Dockerized frontend identity model. When `frontend/Dockerfile` builds `dist` inside Docker and `frontend/.dockerignore` excludes host `dist/`, host `frontend/dist` is diagnostic evidence only.

The V1.13 Docker-internal identity path is:

`CUSTOMER SOURCE -> DOCKER BUILD INPUT -> DOCKER IMAGE -> RUNNING FRONTEND CONTAINER -> NGINX DOCUMENT ROOT -> HTTP-SERVED ASSET -> BROWSER-LOADED ASSET`

For this mode, P7 no longer treats host `frontend/dist` as the deployed artifact authority. Freshness and transaction consistency require container filesystem assets to match HTTP-served assets, and fresh browser evidence must load the served asset. Host dist mismatches do not by themselves prove runtime drift.

P7 V1.13 does not use random timestamp cache busting, does not globally disable Docker cache, and does not make host `dist/` authoritative. If a future customer Dockerfile declares an inert `CANONICAL_FRONTEND_BUILD_INPUT_ID` build arg, P7 can pass the deterministic Docker build input hash through that arg; otherwise it relies on Docker's normal content-addressed build-context cache keys and records the absence of an inert cache-invalidation arg.

## V1.11 Repair Execution Integrity

P7 V1.11 preserves the V1.10 proven Element Plus strategy registry and P6 V1.1 accessibility contract, then hardens execution so those strategies are tested in the actual customer build/runtime context.

V1.11 adds two bounded execution gates:

- Element Plus upload scoped file-input labelling now generates Vue SFC strict-mode-safe callback-ref code. The helper accepts the real template-ref callback shape through `unknown`, narrows native `HTMLElement`, and safely resolves component instances through `$el` without using `any`.
- Post-patch P6 replay now requires runtime asset freshness attestation. P7 records `sourceIdentity`, `buildIdentity`, `distAssetIdentity`, `servedAssetIdentity`, and `browserLoadedAssetIdentity`; KEEP is blocked unless the current built dist entry asset matches the served runtime asset and the browser loads that served asset.

For Dockerized generated customers where `frontend/Dockerfile` copies `dist` into an nginx image, restart alone is not assumed sufficient. The bounded refresh model is `docker compose build frontend && docker compose up -d frontend`; for other deployment models P7 records `UNVERIFIABLE` rather than inventing a generic refresh command.

The V1.11 accessibility KEEP gate is:

`FUNCTIONAL SOURCE PATCH -> BUILD PASS -> RUNTIME FRESHNESS FRESH -> DOM TARGET RESOLVED -> DOM PROPAGATION VERIFIED -> P6 EXACT CHECK PASS -> REGRESSION GUARD PASS -> KEEP`

Build pass alone, a fresh browser profile alone, or patched source hashes alone cannot authorize KEEP.

## V1.10 Proven Element Plus Accessibility Strategies

P7 V1.10 preserves the V1.9 DOM-target propagation keep gate and gates Element Plus accessibility source mechanics through rendered-DOM proof artifacts for the current Vue 3.5.41 / Element Plus 2.14.4 stack.

The only proven Element Plus accessible-name strategies are:

- `ELEMENT_PLUS_INPUT_ACCESSIBLE_NAME`: patch the owned `<el-input>` with `aria-label` / `:aria-label`; custom wrappers such as `SearchInput.vue` must explicitly declare and forward `ariaLabel`.
- `ELEMENT_PLUS_SELECT_ACCESSIBLE_NAME`: patch the owned `<el-select>` with `aria-label` / `:aria-label`; title-only variants are not selected.
- `ELEMENT_PLUS_UPLOAD_FILE_INPUT_ACCESSIBLE_NAME`: label the generated `input[type=file].el-upload__input` through an ownership-scoped component root query; outer `<el-upload aria-label>` and global `document.querySelector('input[type=file]')` repairs are rejected.

Unknown Element Plus accessibility components fail closed as `NO_PROVEN_REPAIR_STRATEGY`. P7 does not use speculative retry fallbacks after DOM propagation failure, and functional source patches still cannot authorize KEEP without fresh P6 BrowserSample replay and DOM target propagation `VERIFIED`.

## V1.9 DOM-Target-Verified Accessibility Repairs

P7 V1.9 preserves the V1.8 ownership tracing and component-API-aware source patching, then adds a separate DOM target propagation gate for accessibility repairs.

The accessibility repair path is now:

`P6 LOGICAL CONTROL -> SOURCE OWNER -> PATCH INTENT CONTRACT -> FUNCTIONAL SOURCE PATCH -> LOCAL SAFETY -> P6 LIVE BROWSERSAMPLE REPLAY -> DOM TARGET PROPAGATION CHECK -> P6 PASS -> REGRESSION GUARD -> KEEP`

Each repair plan group can record:

- `domVerificationTargets`
- `patchIntentContracts`

Each accessibility replay records `domTargetPropagation` with controlled statuses:

- `VERIFIED`
- `NOT_PROPAGATED`
- `TARGET_NOT_FOUND`
- `WRONG_TARGET`
- `AMBIGUOUS`
- `BLOCKED_ENVIRONMENT`

For accessibility repairs, KEEP requires DOM target propagation `VERIFIED`, P6 replay `PASS`, and bounded regression guard `PASS`. A functional source patch alone is not sufficient. A semantic attribute on an outer Element Plus wrapper is not accepted unless the generated interactive control that P6 evaluates receives a P6-recognized accessible-name signal.

Element Plus upload is treated as a distinct layered control: `<el-upload>` is the source component/visible trigger, while the generated `input[type=file]` is the P6 DOM target. V1.9 does not consider `aria-label` on `<el-upload>` sufficient for the generated file input. V1.10 replaces the former label-association candidate with the proven ownership-scoped generated file-input aria-label strategy; global document queries such as `document.querySelector('input[type=file]')` are rejected.

## V1.8 Component-API-Aware Accessibility Repairs

P7 V1.8 preserves the V1.7 component/source hint ranking, V1.6 live BrowserSample invocation, and all earlier transactional rollback/fresh-evidence policies. It adds bounded ownership tracing through Vue child components and rejects non-functional source edits before build/browser replay.

The accessibility repair path is now:

`P6 LOGICAL CONTROL -> RENDERED SELECTOR -> COMPONENT HINT -> BOUNDED CHILD TRACE -> SOURCE CONTROL DECLARATION -> COMPONENT API PATCH -> SEMANTIC PATCH CHECK -> LOCAL SAFETY -> P6 LIVE BROWSERSAMPLE REPLAY`

Supported V1.8 control classifications are intentionally narrow:

- `NATIVE_INPUT`
- `ELEMENT_PLUS_INPUT`
- `ELEMENT_PLUS_SELECT`
- `ELEMENT_PLUS_UPLOAD`
- `ICON_BUTTON`

Supported component-aware accessible-name mechanics are:

- `ACCESSIBLE_NAME_NATIVE_INPUT`
- `ELEMENT_PLUS_INPUT_ACCESSIBLE_NAME`
- `ELEMENT_PLUS_SELECT_ACCESSIBLE_NAME`
- `ELEMENT_PLUS_UPLOAD_FILE_INPUT_ACCESSIBLE_NAME`

The ownership trace is bounded by `MAX_OWNERSHIP_TRACE_DEPTH = 3`. P7 may expand allowed repair targets only to ownership-proven customer-code child components such as `SearchInput.vue` or `EntityMediaEditor.vue`.

Every attempted patch records `patchEffect` and `semanticPatchSignature` in `attemptHistory`. The semantic signature removes comments, P7 markers, and whitespace-only differences. Patch classes rejected before build/browser replay include:

- `COMMENT_ONLY`
- `MARKER_ONLY`
- `WHITESPACE_ONLY`
- `NO_EFFECT`
- `UNSAFE_GLOBAL_DOM_QUERY`

These failures are recorded as `NON_FUNCTIONAL_PATCH`.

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
