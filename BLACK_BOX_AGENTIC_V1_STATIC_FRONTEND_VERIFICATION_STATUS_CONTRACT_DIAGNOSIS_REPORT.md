# Static Frontend Verification Status Contract Diagnosis

## Top Summary

1. **R4 frontend physically existed:** YES; four regular frontend files were inspected.
2. **Shape:** plain HTML/CSS/JavaScript copied into an Nginx image.
3. **Build system:** no npm manifest or application compilation/bundling system; Docker image assembly exists separately.
4. **Application build applicable:** NO for those directly served artifacts. This does not waive image build, artifact verification, runtime or browser acceptance.
5. **Stage 2 reported:** `frontendBuild = {"status":"NOT_PRESENT","durationSeconds":0}`; aggregate `PASS_TO_BLACK_BOX_VALIDATION`.
6. **Producer meaning:** frontend path missing **or** `frontend/package.json` missing, without distinguishing why.
7. **Stage 6 interpretation:** required frontend verification is not PASS. It does not actually establish physical absence. **Stage 6 was NOT_RUN in R4.**
8. **NOT_PRESENT overloaded:** YES; absence, existing unrecognized shape, and potentially inapplicable build are indistinguishable.
9. **Stage 7 static delivery:** static files can be archived and served, but a no-package static frontend cannot pass the current default restore verifier.
10. **Architecture permits static frontends:** YES, by implementation freedom and deployment-neutral design; current verification support is incomplete.
11. **Generic framework defect:** YES; result under-specification plus inconsistent consumer gates.
12. **Custom Print-specific:** NO.
13. **Smallest coherent correction:** explicit existence/applicability dimensions plus one shared frontend verification decision across existing consumers.
14. **New NOT_APPLICABLE status necessary:** NO; OPTIONAL as a nested reporting label. Existing status values plus applicability suffice.
15. **Identical initial/revalidation semantics achievable:** YES. The same low-level verifier is already shared.
16. **Salvage R4:** NO; preserve its blocked evidence unchanged.
17. **Next bounded task:** `FIX_STATIC_FRONTEND_BUILD_APPLICABILITY_AND_SHARED_VERIFICATION_STATUS_CONTRACT`.

## Evidence Boundary

This is read-only diagnosis. No framework/customer code, acceptance criteria, or R4 artifact was edited. No Codex CLI invocation, test suite, customer generation, repair, runtime startup, browser acceptance, delivery, or R5 attempt was run. Only the two requested diagnosis documents were created.

**Important correction to the task's observed-sequence wording:** there is no executed R4 Stage-6 revalidation result. The R4 machine artifact explicitly records `stage6Executed=false`, zero repair rounds, and Stage 7 NOT_REACHED. Its run inventory contains no revalidation-result file. The rejection discussed here is the exact result implied by production code if a valid frozen revalidation context and otherwise passing checks are supplied, not an observed post-repair R4 failure. See [r4Benchmark](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/black-box-agentic-v1-clean-e2e-benchmark-custom-print-r4-20260905T010101Z/clean-e2e-benchmark-result.json) and [r4Report](/Users/liuchenghan/Developer/canonical-business-template-blackbox/BLACK_BOX_AGENTIC_V1_CUSTOM_PRINT_R4_CLEAN_END_TO_END_BENCHMARK_REPORT.md:30).

## R4 Facts

Frontend path: `/Users/liuchenghan/Developer/canonical-workflow-blackbox-customers/black-box-agentic-v1-clean-e2e-benchmark-custom-print-r4-20260905T010101Z/customer/frontend`.

| File | Bytes | Role |
| --- | ---: | --- |
| Dockerfile | 205 | Copies the three assets into Nginx; no source transform |
| index.html | 2831 | Served HTML |
| app.js | 23479 | Browser JavaScript |
| styles.css | 3835 | Styles |

There is no `package.json`. This classification comes from the actual files and deployment recipe, **not from a framework static detector**, because none exists. The Dockerfile's explicit COPY operations and startup command establish that no separate application-source build is declared. Its image build is a separate applicable operation. See [r4Dockerfile](/Users/liuchenghan/Developer/canonical-workflow-blackbox-customers/black-box-agentic-v1-clean-e2e-benchmark-custom-print-r4-20260905T010101Z/customer/frontend/Dockerfile:1) and [r4Compose](/Users/liuchenghan/Developer/canonical-workflow-blackbox-customers/black-box-agentic-v1-clean-e2e-benchmark-custom-print-r4-20260905T010101Z/customer/docker-compose.yml:1).

The native independent Stage-2 frontend result is exactly:

```json
{"durationSeconds": 0, "status": "NOT_PRESENT"}
```

The generator's own `frontendBuild` claim was also NOT_PRESENT, with a note that builds/startup were not attempted by the agent. That self-report is separate from the independent verifier and cannot authorize acceptance. Stage 2 subsequently rebuilt container images and started the Compose services. See [r4NativeStage2](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/black-box-agentic-v1-clean-e2e-benchmark-custom-print-r4-20260905T010101Z/stage2/stage2-generation-result.json).

| Concept | Actual R4 evidence |
| --- | --- |
| Frontend exists | YES |
| Application source-build step applicable | NO |
| Docker image build applicable / completed | YES / PASS |
| Independent frontend verification | NOT_PRESENT; no build command or static-artifact check |
| Compose startup / ps | PASS |
| Native frontendReachable flag | true, derived only from successful ps |
| Actual frontend HTTP reachability | NOT_VERIFIED |
| Stage 4 browser behavior / backend integration | NOT_RUN |
| Stage 6 result | NONE; NOT_RUN |
| Stage 7 result | NONE; NOT_REACHED |

The historical cleanup completed. This diagnosis did not restart it to fill the HTTP evidence gap.

## Production Trace

1. **Detection and verification:** [producer](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/generation/provider/boundary.py:557) tests only frontend path existence and `package.json` existence. Either negative returns the same NOT_PRESENT dictionary. With a package, it installs dependencies if `node_modules` is absent and runs `npm run build`. It does not detect Vite, inspect build applicability, recognize static artifacts, or classify another frontend build toolchain.
2. **Initial generation aggregation:** [stage2Aggregation](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/generation/provider/boundary.py:711) admits frontend PASS **or NOT_PRESENT**. It does not consult the frozen plan's frontend requirement.
3. **Canonical finding handoff:** [canonicalFindingHandoff](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/generation/provider/boundary.py:621) suppresses PASS, NOT_PRESENT and NOT_RUN. Thus neither a truly missing frontend nor R4's unverified static frontend produces a frontend failure finding through this path.
4. **Neutral real acceptance/revalidation:** [realRevalidationAggregation](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/acceptance_revalidation.py:133) calls the same `verify_frontend_build`, then requires both backend and frontend status PASS. Tests may be PASS or NOT_PRESENT. Frontend NOT_PRESENT makes the build aggregate FAIL; because finding handoff emitted nothing, the fallback adds FRAMEWORK / “Required backend/frontend build was not verified.” Final aggregation yields BLOCKED and later gates are not reached.
5. **Repair binding:** [repairDefaultRealRevalidator](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/repair/bounded_repair.py:358) selects the neutral real validator for the production repair path. The live smoke also calls that same validator for initial acceptance: [initialRealValidationUsage](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/repair/tests/run_live_revalidation_smoke.py:34).
6. **Portable restore:** [stage7DefaultVerifier](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/delivery/portable_delivery.py:305) calls the same frontend verifier. [stage7Aggregation](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/delivery/portable_delivery.py:317) requires frontend PASS plus backend PASS, runtime PASS and both HTTP reachability booleans. It would reject NOT_PRESENT even with a reachable static page.
7. **Delivery ownership consequence:** absent an environment status, [stage7FailureOwnership](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/delivery/portable_delivery.py:419) labels failed restore verification CUSTOMER_DELIVERY. For this unsupported static verification shape that would misattribute the propagated framework coverage gap. This is source-derived, not an R4 delivery observation.

The duplication is in **aggregation policy**, not three separately implemented frontend build engines. There is no typed/shared independent frontend verification model carrying existence or applicability. The shared function returns an under-specified dictionary.

Within `RealAcceptanceRevalidator` itself, initial acceptance and post-repair acceptance already have identical semantics. The drift is between Stage 2's initial generation/build entry point and the neutral real validator, with Stage 7 applying another strict predicate.

## Exact Divergence

| Item | Finding |
| --- | --- |
| First information loss | `verify_frontend_build` conflates missing frontend and missing npm metadata at boundary.py:559 |
| Expected independent fact | Required frontend exists; source-build applicability is separately determined |
| Actual producer value | NOT_PRESENT with duration 0 and no distinguishing fields |
| Stage-2 consumer | Allows NOT_PRESENT and emits PASS_TO_BLACK_BOX_VALIDATION when other checks pass |
| Real-validation consumer | Requires PASS; receives no proof that an omitted build is valid |
| Code-derived rejection | Build FAIL, FRAMEWORK finding, overall BLOCKED; assuming valid context and otherwise successful checks |
| First actual R4 stop | Benchmark-level verification coverage guard; native Stage-2 aggregate did not fail |

It is imprecise to say Stage 6 “knows the frontend is absent.” It knows only that required verification is not PASS. A Stage-6-only change cannot recover the existence/applicability information discarded by the producer.

## Status Semantics Map

The following non-R4 cases are code-derived paths, not newly executed customer tests.

| Concept | Current Stage 2 Status | Current Stage 6 Meaning | Actual Customer Truth | Semantically Correct? |
| --- | --- | --- | --- | --- |
| Frontend missing entirely | frontendBuild.status=NOT_PRESENT; Stage 2 may still pass if other gates pass | Not PASS, so build aggregate FAIL; no native finding for NOT_PRESENT; fallback FRAMEWORK blocker | Required artifact absent | NO: Stage 2 may silently waive a required frontend; Stage 6 cannot distinguish absence from unsupported verification |
| Static HTML/CSS/JS, no build metadata | frontendBuild.status=NOT_PRESENT; no independent asset/build verification; accepted by Stage 2 | Required frontend verification not proven; build aggregate FAIL | Frontend exists; no application compilation/bundling step; separate image build may apply | NO |
| Npm/Vite frontend with build script | npm install if needed, then npm run build; no actual Vite detection | Consumes returned PASS/FAIL/TIMEOUT | Recognized npm path; applicable declared build | YES for successful/failed commands, but result lacks explicit existence/applicability |
| Frontend build succeeds | frontendBuild.status=PASS | Build subgate accepted if backend/tests also acceptable | Build command completed; runtime/UI behavior still unproven | YES within build scope |
| Frontend build fails | frontendBuild.status=FAIL; Stage 2 FAIL and customer finding | Build aggregate FAIL; canonical CUSTOMER_CODE finding; repair may be eligible | Failed build, not missing frontend | YES for ordinary command failure |
| Existing frontend with unknown/non-npm toolchain | NOT_PRESENT if package.json absent | Required verification not proven; FRAMEWORK block | Frontend exists; build applicability unknown, not necessarily false | NO |
| Package.json exists, build script absent | Attempts npm run build anyway; normally FAIL | Customer-owned failed build | Could be incomplete npm app or no-build artifact; current verifier does not classify | NO universal semantic; only command failure is established |
| Frontend runtime reachable | Separate runtimeStartup PASS from Compose ps; frontendBuild status unchanged | Owned runtime HTTP probe can PASS only after build gate passes | Reachability is independent of compilation; R4 has no HTTP evidence | NO for Stage-2 claimed reachability; distinct from the primary build-contract issue |
| Frontend runtime unreachable | Compose up failure gives FAIL; successful ps can still yield PASS/true despite HTTP failure | Owned runtime HTTP probe fails if reached; acceptance cannot PASS | Served frontend unavailable | Stage 6/7 fail closed; Stage 2 ps-only inference is insufficient |

## Current Vocabulary

The agent-owned `generation-result.json` schema uses string build claims, while independent verification uses dictionaries. Do not confuse those two interfaces. The initial/revalidation mismatch is between consumers of the **same independent result**, not caused by reading the agent's status claim.

| Status | Current Producer Use | Consumer / Contract Use | Assessment |
| --- | --- | --- | --- |
| PASS / FAIL | Actual command result; independent verification object | Allowed agent build claims; applicable build gates consume these | Existing |
| NOT_PRESENT | Returned for both no frontend and no package.json | Accepted by Stage 2; ignored by finding handoff; rejected by real revalidation/restore | Overloaded |
| NOT_RUN | Frontend placeholder after generation-result capture error; accepted as no finding by handoff | Not allowed in agent frontendBuild enum; no positive applicability meaning | Existing, but needs explicit applicability to describe deliberate build omission |
| NOT_APPLICABLE | No production usage in the black-box verification contract found | Not allowed by agent frontendBuild schema/validator or canonical Stage-2 finding status set | Optional nested label, not needed with applicability=false |
| BLOCKED | Used by acceptance/revalidation/repair/delivery aggregate layers | Not a frontend command result or accepted Stage-2 finding input status | Existing aggregate status, not interchangeable with a build status |
| TIMEOUT | Possible frontend command result from run_command | Canonical findings map to ENVIRONMENT; real validation blocks | Existing |
| ENVIRONMENT_BLOCKED | Shared finding contract recognizes it; other build verifiers emit it | Frontend verifier does not itself normalize missing-tool OSError; real validator catches OSError as ENVIRONMENT | Existing shared mechanism, not a guaranteed frontend producer result |
| UNSUPPORTED_BUILD_SYSTEM | Recognized by shared findings/backend detection | Frontend producer never emits it for unknown non-npm layouts | Existing suitable unsupported-classification outcome |

The generation schema, hand-written schema validator, and compiled-prompt result instructions all allow agent frontendBuild PASS/FAIL/NOT_PRESENT only: [generationSchema](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/generation/schemas/generation-result-v1.schema.json:24), [runtimeSchemaValidator](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/generation/provider/boundary.py:258), [promptResultInstructions](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/generation/prompt_compiler.py:198). They provide no semantic definition separating artifact absence from build applicability. A global NOT_APPLICABLE string replacement would therefore break existing contracts.

Every affected frontend propagation point is in the production trace above. Related non-frontend uses illustrate why a global rewrite is inappropriate:

- Node backend verification already separates overall PASS from nested `buildStatus=NOT_PRESENT` when a missing build script is replaced by actual JavaScript syntax verification (boundary.py:531).
- Backend detection reports backendExists=false for absence; its verifier returns top-level NOT_PRESENT with backendKind=NONE (boundary.py:318 and :543).
- Python dependency-install absence uses a nested NOT_PRESENT (boundary.py:441).
- Absent supported customer tests use NOT_PRESENT/count 0 (boundary.py:586). The aligned absence policy must remain intact.

## Architectural Intent

**Static frontends are permitted; complete pure-static verification is not implemented.** These are different claims.

The Master Prompt preserves frontend structure and component freedom and says the backend/frontend directory convention is not a semantic validation contract. It does not require React, Vue, npm or `package.json`: [generationFreedom](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/generation/prompts/master-generation-prompt-v1.md:9).

Engineering standards require buildable deliverables and independent startup instructions, but do not equate “buildable frontend” with “npm compilation.” R4 supplied an Nginx Dockerfile that built successfully and copies ready-to-serve assets. Its no-npm shape does not itself violate that requirement: [buildableDeliveryRequirement](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/generation/prompts/engineering-standards-v1.md:14). Agent omissions in its own completion attempts and untested business behavior are separate; they do not establish that a static frontend is forbidden.

Stage 7 retains static assets in packaging and starts implementation-neutral Compose services. However, its restore acceptance still requires an npm-verifier PASS for the frontend. It is not evidence of a functioning no-package static verification path.

The current tests explain the uncovered case:

- Stage-2 aggregate tests replace the verifiers with status-returning lambdas: [stage2MockedBuildTests](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/generation/tests/test_stage2_generation.py:387).
- The real-revalidation fixture serves an HTML page but creates frontend package.json with a `node --check` build script: [realFixtureHasNpmBuild](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/repair/tests/revalidation_fixture.py:34).
- The Stage-7 live fixture looks static, but inherits `package.json` with `build: echo built` from setUp. It therefore does not test a truly no-package static frontend: [stage7FixtureHasNpmBuild](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/delivery/tests/test_portable_delivery.py:39), [stage7LiveStaticLookingFixture](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/delivery/tests/test_portable_delivery.py:287).
- The prior R3 customer is a React/Vite npm frontend with `vite build`; it exercises the recognized path, not pure-static support: [priorR3NpmFrontend](/Users/liuchenghan/Developer/canonical-workflow-blackbox-customers/black-box-agentic-v1-clean-e2e-benchmark-custom-print-r3-20260904T163000/customer/frontend/package.json:1).

No customer business defect has been proven by this diagnosis. “Customer Functional Defect = NO” below means **none established by this status issue**, not that R4's UI or workflows are accepted.

## Required Frontend Authority

The frozen plan is the authority for business/UI requirements. R4 has 14 REQUIRED BROWSER obligations and explicit UI requirements, so its frontend is required. Existing Stage-4 selection reads REQUIRED/BROWSER metadata without parsing domain wording: [browserAuthority](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/browser_acceptance/browser_acceptance.py:126). The UI brief already derives browser/visual needs from that generic evidence metadata: [uiBriefObligations](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/generation/ui_brief.py:46).

Current Stage 2 does not accept that requiredness as a verifier input. The neutral real validator instead assumes a full stack, requiring both frontend and backend service/port coordinates and successful verification. Stage 7 similarly demands both build and HTTP gates. Generation-result self-report and generated runtime metadata cannot override the frozen requirement.

The bounded correction should reuse the existing full-stack expectation and generic frozen obligation selection where needed. No Custom Print parser, optional-frontend product redesign, or new application-description DSL is warranted.

## Cross-Frontend Matrix

| Shape | Detection Today | Build Required? | No-Build Result Today | Runtime / Browser |
| --- | --- | --- | --- | --- |
| Pure static HTML/CSS/JavaScript | No static detector; no package.json returns NOT_PRESENT | No application source build for directly served artifacts; container image assembly remains applicable | NOT_PRESENT | Compose can build/serve static assets; Stage 2 uses ps, real validation and Stage 7 use HTTP if reached; Required BROWSER obligations still require real served UI/backend evidence |
| Npm build-script frontend, including Vite/React/Vue or another npm toolchain | frontend/package.json existence only; no framework-specific detection | Current code always executes npm run build | No package.json => NOT_PRESENT; package.json without build script => command FAIL | Separate Compose/owned HTTP readiness; Required BROWSER obligations; build does not replace behavior |
| Static page behind a Node server with an npm build/syntax-check script | Npm path; this is how the real-revalidation fixture is recognized | Declared command is executed even if it only checks server syntax | NOT_PRESENT if package removed; not a pure-static fallback | Node service serves assets, generic HTTP probe; Required browser obligations |
| Other non-npm toolchains, server-rendered UI outside frontend/, or custom layouts | No dedicated frontend verification branch found | Unknown to current frontend verifier | NOT_PRESENT; non-npm metadata is not inspected | Runtime engine can start configured services, but frontend build gate remains unsupported; Browser runner itself is implementation-neutral with a valid adapter |

No additional dedicated frontend verifier beyond the npm command path was found. The runtime and browser engines are more implementation-neutral than the build gate; that does not make unsupported frontend shapes fully accepted.

## Root Cause

**Primary: NOT_PRESENT_STATUS_OVERLOADED.**

Secondary: INITIAL_AND_REVALIDATION_CONTRACT_DRIFT, missing frontend detection/result dimensions, and propagation into Stage 7.

This affects multiple layers: the producer loses information; Stage 2 treats the ambiguous result as success-compatible; finding handoff suppresses it; real revalidation and delivery require positive verification but cannot recover its meaning.

Class B, “Stage-6 aggregator misinterprets NOT_PRESENT,” describes the symptom only. Its refusal to pass an unverified required frontend is conservative and should not be removed. Class C applies to the generic non-npm result path, not a faulty explicit static handler. Class E describes missing implemented coverage, **not a documented architecture decision to disallow static frontends**.

## Minimal Correction

Choose **Option B plus a narrowly scoped Option D**:

- Add independent `frontendExists` and `buildStepApplicable` facts. Applicability must be true, false, or unknown; missing package.json alone proves neither static validity nor inapplicability.
- Keep overall frontend verification status distinct from the build substep. Existing PASS/FAIL plus NOT_RUN for the build phase suffice when applicability is explicit.
- An established static artifact may have `frontendExists=true`, `buildStepApplicable=false`, and `buildStatus=NOT_RUN`. Overall frontend verification can be PASS only after positive generic artifact verification, never merely because a build was omitted.
- A required missing frontend must produce a concrete failed verification with absence evidence. A present but unsupported/unknown shape must remain unsupported/blocked, not silently become static.
- Share one frontend verification decision among Stage 2, neutral initial/post-repair validation, and Stage-7 restore. Preserve the canonical customer/environment/framework finding ownership.
- Keep real served-runtime HTTP checks, Stage 4 behavior/backend integration, Stage 5 visual checks and Stage 7 identity/restore checks independent and mandatory.

**NOT_APPLICABLE is OPTIONAL, not necessary.** Explicit applicability=false plus existing NOT_RUN communicates why the build did not execute; NOT_RUN with true/unknown applicability must never grant success. A future nested NOT_APPLICABLE label could improve readability, but introducing it at the current top-level boundary would require schema/finding/consumer migration without adding information. This diagnosis recommends no new top-level status or generation-result schema change.

Option A alone is insufficient because “no build system recognized” includes broken/unknown apps. Option C is unsafe because the current result has only status and duration. Option D should share this small decision, not rebuild the whole validation pipeline.

### Generic Static Responsibilities

Verify expected artifacts exist, are readable, and remain tied to the customer source snapshot. Establish positive evidence for the no-source-build shape using artifacts and existing deployment/serving evidence. Existing unknown layouts must fail closed. Do not add a universal `index.html exists => PASS` rule or infer “static” from package absence.

Container startup is not HTTP readiness. Actual HTTP readiness is only a prerequisite to Stage 4, not proof of usable UI or delivery readiness. Stage 4 must still exercise real workflows and backend integration: [browserEvidenceValidation](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/browser_acceptance/browser_acceptance.py:320). The existing owned runtime and restore paths already perform HTTP probes: [realRuntimeHttp](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/acceptance_runtime.py:90), [stage7Http](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/delivery/portable_delivery.py:267). Stage 2's ps-only reachability assertion is an evidence limitation recorded here, not a second fix being implemented or a reason to widen the bounded frontend-status task.

## Future Tests Only

- **A. Required frontend missing entirely:** Consistent FAIL with absence evidence; no silent Stage-2 pass.
- **B. Positive static artifact/deployment evidence without package.json:** Exists true; source-build applicability false; build NOT_RUN; independent artifact verification required.
- **C. Npm/Vite build PASS:** Applicable true; build PASS; same verification decision in each consumer.
- **D. Npm/Vite build FAIL:** Applicable true; failure preserved; canonical customer finding, no fallback to static.
- **E. Static frontend reachable:** Actual owned HTTP evidence passes runtime gate; browser acceptance remains separate.
- **F. Static frontend unreachable despite existing files/image:** Runtime cannot PASS; no static/no-build exception bypasses readiness.
- **G. Same frozen inputs/source before and after repair:** Identical frontend semantics across Stage 2 and neutral real validator; no invocation of repair needed merely to compare policy.
- **H. Stage-7 restore of accepted npm/static sources:** Same frontend contract plus independent runtime/HTTP and identity gates; missing frontend still fails.
- **I. Unknown/no-package tree, empty frontend or lone placeholder index.html:** Never automatic PASS or automatic not-applicable; explicit unsupported/incomplete evidence.
- **J. Package metadata exists but build command absent or malformed:** Positive applicability classification or explicit failure/unsupported state; no blanket static inference.
- **K. Tool absent, timeout, or environment blocker:** Owning environment/blocker retained; no PASS and no silent missing-artifact status.

These tests were recommended, not implemented or run. Tests E/F must use actual runtime reachability evidence and ensure a no-build frontend result cannot bypass a failing runtime gate. The future parity tests compare frontend verification semantics, not pretend that Stage 2's ps evidence is equivalent to HTTP or full acceptance.

## Safety Verification

Before/after read-only fingerprints cover 651 pre-existing framework/report files, all 22 files in the R4 run, and 13 customer source/config/result files. Dependency/build/cache and Git metadata are excluded from the source snapshots. No source/runtime-producing commands were run. The original untracked R4 report and run directory remain untouched.

Only these new outputs are allowed in this task:

- [Diagnosis JSON](/Users/liuchenghan/Developer/canonical-business-template-blackbox/static-frontend-verification-status-contract-diagnosis.json)
- This report.

## Required Final Lines

R4 Frontend Exists = YES
R4 Frontend Type = STATIC_HTML_CSS_JAVASCRIPT_SERVED_BY_NGINX
R4 Frontend Build System Present = NO
R4 Frontend Build Step Applicable = NO
R4 Stage 2 Frontend Verification Status = NOT_PRESENT
R4 Stage 6 Frontend Verification Interpretation = REQUIRED_VERIFICATION_NOT_PASS; R4 execution NOT_RUN

NOT_PRESENT Semantically Overloaded = YES
Missing Frontend And Build-Step-Not-Applicable Are Distinguishable Today = NO
Initial Validation And Real Revalidation Use Identical Frontend Semantics = NO
Static Frontend Supported By Current Architecture = YES

The final YES means permitted by architectural intent, not that the current no-package verification path is complete. Build applicability above refers to application compilation/bundling, not Docker image assembly.

Primary Root Cause = NOT_PRESENT_STATUS_OVERLOADED
Generic Framework Defect = YES
Custom Print-Specific Defect = NO
Customer Functional Defect = NO

Recommended Status Contract = Explicit frontendExists/buildStepApplicable plus shared overall verification and separate build/runtime outcomes
NOT_APPLICABLE Needed = OPTIONAL
Frontend Existence Must Be Tracked Separately From Build Applicability = YES
Stage 2 And Stage 6 Should Share One Frontend Verification Contract = YES
Stage 7 Semantics Should Remain Compatible = YES

Custom Print-Specific Rules Proposed = 0
Static Frontend Business Rules Proposed = 0
Frontend Framework DSL Proposed = NO
Frontend Source Semantic Scanner Proposed = NO
Naive NOT_PRESENT==PASS Fix Recommended = NO

Framework Changes During Diagnosis = 0
Customer Changes During Diagnosis = 0
R4 Evidence Changes During Diagnosis = 0
Codex Agent Invocations During Diagnosis = 0
Benchmark Attempts During Diagnosis = 0

Recommended Next Action = FIX_STATIC_FRONTEND_BUILD_APPLICABILITY_AND_SHARED_VERIFICATION_STATUS_CONTRACT

STATIC FRONTEND VERIFICATION STATUS CONTRACT DIAGNOSIS COMPLETE
