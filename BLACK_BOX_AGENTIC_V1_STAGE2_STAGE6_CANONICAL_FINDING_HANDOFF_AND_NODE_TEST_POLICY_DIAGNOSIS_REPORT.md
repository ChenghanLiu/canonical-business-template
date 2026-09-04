# Stage 2 to Stage 6 Handoff and Node Test Policy Diagnosis

1. **Actual R3 finding:** `{id, owner, severity, summary, evidence, source}` inside `{"findings":[...]}`. This was manually authored by the benchmark session. Production Stage 2 emits check results, not this finding JSON.
2. **Actual Stage-6 expectation:** dictionaries using `findingId, stage, failureOwner, expectedResult, actualResult`, optional acceptance links, and recognized evidence fields. There is no formal input-finding schema validator.
3. **First incompatibility:** `route_findings()` reads `failureOwner`; R3 supplied `owner`. The lookup returns `None`, routes to non-repairable, and blocks before a repair round.
4. **Why it exists:** no production Stage-2 canonical finding producer/handoff exists; the manual handoff invented field names. Stage 6's collector only handles Stage 3/4/5 results.
5. **Effective model count:** 2 representations at the R3 handoff: one implicit Stage-6 model and one incompatible ad-hoc R3 model. There is only one intended canonical model and zero formal shared finding schemas.
6. **Do Stage 3/4/5 share it?** PARTIAL. Their native results differ; `collect_findings()` converts their failure items into the same Stage-6 dictionary. They do not emit that dictionary directly.
7. **Pre-acceptance support without fake IDs?** YES at the dictionary/router level. Null or absent `obligationId` and empty requirement links are already possible. The initial Stage-2 production path is missing.
8. **Consumer too narrow or wrong producer?** Both a missing initial producer integration and a collector limited to Stage 3/4/5. The router itself is stage-agnostic; adding a special Stage-2 branch there would be unnecessary.
9. **Is missing npm test a customer defect?** NO, solely on absence. Current Node build verification imposes a test command although the separate test phase and generic contract allow absent customer tests.
10. **Python:** dependency/syntax checks can pass with `customerTestStatus=NOT_PRESENT`; a regression explicitly verifies this.
11. **Maven:** a successful `mvn test` can yield backend PASS with zero discovered tests. However, the framework records the command as `customerTests=PASS, count=1`, not NOT_PRESENT.
12. **Node policy inconsistent?** YES, both across stacks and between the Node build and customer-test functions.
13. **One defect or two?** Two independent defects explain the observed path: finding handoff integration and Node test-absence policy. Additional unreached revalidation limitations are documented below.
14. **Smallest coherent correction:** one shared internal finding constructor/validator used at the producer boundary, plus a separate metadata-aware Node build/test correction. No aliases or second model.
15. **Fix first:** the finding handoff, including real independent revalidation at its existing execution boundary; then Node policy.
16. **Resume/salvage R3?** NO. Preserve its artifacts and use a fresh lineage only after corrections and focused regressions.
17. **Next bounded task:** `FIX_STAGE2_TO_STAGE6_CANONICAL_FINDING_HANDOFF`, followed by `ALIGN_NODE_CUSTOMER_TEST_ABSENCE_WITH_GENERIC_BUILD_VERIFICATION_POLICY`.

Task = DIAGNOSE_STAGE2_TO_STAGE6_CANONICAL_FINDING_HANDOFF_AND_NODE_TEST_POLICY  
Task Type = HIGH_REASONING_READ_ONLY_ARCHITECTURE_DIAGNOSIS  
R3 Benchmark = black-box-agentic-v1-clean-e2e-benchmark-custom-print-r3-20260904T163000

## Evidence and Scope

The diagnosis reads current production code, tests, prompt modules, the R3 requirements and check results, the actual handoff JSON, and the blocked repair result. No builds, customer tests, acceptance adapters, repair controllers, or Codex agents were invoked.

A read-only Python process with bytecode writing disabled evaluated three existing pure helpers: routing the unchanged R3 list, summarizing the unchanged record, and inspecting the default revalidator's return value. It confirmed `BLOCKED`, zero repairable records, and an empty serialized finding. It did not invoke `run_bounded_repair()` or alter the finding.

The independent Stage-2 evidence is at [stage2-generation-result.json][R3Checks], outside the customer source directory in its parent. It records:
- Codex execution PASS, exit 0, 124.889 seconds.
- Backend verification FAIL, exit 1, 0.431 seconds, missing `test` script.
- Customer tests NOT_PRESENT, count 0.
- Frontend build PASS.
- Runtime startup PASS and two reachability flags set true.

Those last flags are **not independent HTTP reachability proof**: [verify_runtime_startup][Runtime] sets both from successful `docker compose ps`, without sending an HTTP request. This audit does not promote the historical flags into stronger evidence.

The [R3 repair result][R3Repair] contains `roundsExecuted: 0`, `initialFindings: [{}]`, `finalRemainingFindings: [{}]`, `status: BLOCKED`, and `repairBudgetExhausted: false`. The Stage-6 controller was reached; the Codex repair method was never reached. Stages 3/4/5 and delivery did not run.

The authoritative [historical report][R3Report] remains unchanged. Its description of a “Stage-2-produced” finding is too broad: the preceding session manually wrote this artifact. Its failure-owner label `FRAMEWORK/REPAIR-CONTRACT-INPUT` is descriptive prose, not an owner enum from production code.

## Producer and Consumer Map

| Producer | Produced type/schema | Consumer | Expected input | Compatible? |
| --- | --- | --- | --- | --- |
| Stage 2 build/runtime | Stage-2 result wrapper with backendBuild/frontendBuild/customerTests/runtimeStartup command results | Stage-6 initial loader/router | Canonical finding list, or Stage-3/4/5 wrappers accepted by collector | NO; no Stage-2 finding producer or initial collection path |
| R3 manual orchestration | findings list of id/owner/severity/summary/evidence/source | Stage-6 direct findings branch | failureOwner plus canonical context | NO |
| Stage 3 backend acceptance | obligationResults with status, failureOwner, expected/actual results, HTTP interactions and evidence | collect_findings(stage3_result) | Stage-3 result wrapper | YES through existing collector for normal customer failures; not direct canonical emission |
| Stage 4 browser acceptance | obligationResults with status, failureOwner and browser/screenshot/network/console references | collect_findings(stage4_result) | Stage-4 result wrapper | YES through existing collector; BROWSER_ADAPTER normalization occurs |
| Stage 5 Visual QA | blockingFindings: code/severity/message/viewport/route/element/evidence | collect_findings(stage5_result) | Visual result directly or visualQa wrapper | YES for blocking items; owner defaults to CUSTOMER_UI |
| Stage 5 diversity | templateCollapseFindings: code/severity/message/system IDs/metrics | collect_findings(stage5_result) | uiDiversity member of Stage-5 wrapper | YES with that wrapper; raw diversity result alone is not consumed |
| Stage-6 collectors | Implicit canonical finding dictionaries | route_findings, evidence_bundle, compile_repair_prompt | Same keys | YES; input strictness and evidence retention are incomplete |

[Stage-2 result construction][S2Result] has no `findings` member, no `failureOwner`, and no call to the repair module. [Stage-2 executor][S2CLI] ends by printing its result and returning an exit code. Searches of production Python call sites found only Stage 6's own CLI calling `run_bounded_repair()`; tests inject mock providers/revalidators. There is no checked-in R3 orchestration program completing this handoff.

The current normalization function is [collect_findings][Collector], owned privately by Stage 6. It is not a generic finding constructor that Stage 2 forgot to call. The Stage-1 [models module][Models] contains requirements/obligation/ambiguity models, not a finding model. Older P5/P6 finding schemas elsewhere in this repository are not imported by the black-box Stage-2/6 path and are not evidence of a versioned compatibility requirement.

## Exact R3 Field Comparison

“Required” below describes actual consumption, not a schema that does not exist. Only owner membership is enforced before routing; the recommended strict core appears later.

| Field | R3 value/shape | Stage-6 expected value/shape | Semantic equivalent? | Mismatch | Required/optional today | Likely owner |
| --- | --- | --- | --- | --- | --- | --- |
| Finding ID | id = R3-STAGE2-BACKEND-BUILD-001 | findingId string | Intent yes; key no | Renamed key; ID lost in summary/tracking | Used for convergence; not validated | Benchmark producer/shared contract |
| Owner | owner = CUSTOMER_CODE | failureOwner in customer owner set | Value yes; key no | Immediate routing failure | Operationally required for repair | Benchmark producer/shared contract |
| Category/type | None | No universal field; stage gives origin, visual code remains evidence | Not applicable | None required | Absent from routing contract | No extra category needed |
| Status | None | No finding status; existence means unresolved | Yes | No mismatch | Not required | Producer selects failures |
| Severity | REQUIRED | Not consulted by router | No formal equivalence | Dropped, not causal | Not required; collector selects blocking items upstream | Producer |
| Message/summary | summary string describing absent script | expectedResult and actualResult | Partial; no separate expectation | Summary discarded | Used in repair prompt; not validated | Producer/shared contract |
| Obligation ID | None | obligationId null/absent or real ID | Yes before acceptance | No mismatch | Optional in practice | Producer; never fabricate |
| Requirement IDs | None | sourceRequirementIds list or absent | Yes before acceptance | No mismatch | Optional in practice | Producer; use only real linkage |
| Evidence | evidence = npm error Missing script: test | Recognized evidence fields; expected/actual context | Intent yes; shape no | Scalar generic evidence ignored | Evidence useful, not enforced | Producer plus summary contract |
| Evidence references | None | screenshotRefs/networkEvidenceRefs/consoleEvidenceRefs/readBackEvidenceRefs; no generic evidenceRefs today | No | R3 command-log reference missing; no common ref channel | Optional today | Shared contract |
| Source/layer | source = Stage 2 independent backend build verification | stage string | Intent yes; key no | Source discarded | Included in summary; not validated | Producer/shared contract |
| Repair eligibility | No field | Derived from failureOwner | Conceptually yes | owner key not read | Derived; no stored flag | Stage-6 router |
| Metadata | None | No universal metadata field | Not applicable | None needed | Not required | Keep execution data in evidence |

Every R3 record key is outside [summarize_finding][Summary]'s allowlist. Hence the preserved `[{}]` is deterministic data loss during reporting, not proof that the loader received an empty object. The loader does not issue a schema-validation error; it loads the non-empty list unchanged, then ownership routing blocks.

## First Divergence and Model Ownership

Primary classification: **STAGE2_AD_HOC_JSON**. Contributing classifications: **ORCHESTRATOR_MANUALLY_RESHAPES_FINDINGS**, **PRE_ACCEPTANCE_FINDINGS_NOT_MODELED**, and **EVIDENCE_SHAPE_DRIFT**.

The earliest concrete divergence is manual construction of `initial-findings.json` from the check result. The missing production integration predates that action. There is no evidence of a legacy Stage-2 finding serializer, an ignored shared constructor, or schema-version drift. `CUSTOMER_CODE` itself is valid; this R3 failure is not owner-enum drift.

Effective count 2 refers only to incompatible representations on this handoff. It does not mean the framework deliberately maintains two canonical standards. The distinct Stage-3/4 obligation-result and Stage-5 measurement formats serve evidence/accounting purposes and should remain intact.

The smallest neutral authority would be a single internal `requirement-workflow/blackbox/findings.py` containing the constructor/validator and owner vocabulary used by producers and the consumer. This relocation is justified by the current consumer-private definitions and lack of input validation, not by a desire for another architectural layer. Do not make Stage 2 import repair orchestration merely to construct a record.

There is no per-finding schema version today. `schemaVersion: 1` on evidence bundles/results and `black-box-bounded-repair-v1` version the wrappers/controller; they do not validate incoming findings. A simple internal V1 contract is sufficient; no negotiation or alias compatibility is warranted.

## Existing Stage 3–5 Coverage and Limits

[Stage 3][S3] and [Stage 4][S4] return per-obligation results with consistent expected/actual/owner/linkage keys. The collector adds finding IDs, origin, and selected evidence. [Visual QA][Visual] and [diversity][Diversity] emit measurement findings; the collector supplies canonical expected/actual/owner context. Ordinary CUSTOMER_CODE and CUSTOMER_UI items can reach repair through these existing call paths.

This is **partial integration**, not proof of a live closed loop:
- Stage 3 accepts `CUSTOMER_RUNTIME`; Stage 6 neither repairs nor normalizes it. It becomes non-repairable even when the underlying issue is customer configuration. Set a coherent producer owner policy in the shared contract; do not add aliases.
- Stage 4's `BROWSER_ADAPTER` becomes `ACCEPTANCE_ADAPTER` in the current collector. This is existing normalization, not a recommendation to expand compatibility fallbacks.
- Stage 3 collection retains HTTP/read-back/auth/negative evidence but not every original evidence field, such as sideEffects or normalizedFacts. Stage 4 collection does not retain all nested evidence. References to complete original results avoid these losses.
- Visual screenshot references live at the result level, but the collector reads each finding's screenshotRefs; the normal visual finding constructor does not set that field. Those screenshot links are lost.
- A visual adapter execution failure produces BLOCKED with empty blockingFindings. Initial collect_findings returns no finding for it, so that path can look repair-clean. After a round, a top-level Stage-5 BLOCKED status can instead be converted to CUSTOMER_UI by generic status fallback without the missing owner. Correct failure ownership is not guaranteed.
- Raw diversity results require the existing uiDiversity wrapper. A generic shared repair finding must not depend on callers guessing that wrapper.

The original architecture prose uses ACCEPTANCE_TEST/UI_QUALITY while production uses ACCEPTANCE_ADAPTER/CUSTOMER_UI, and mentions stored eligibility. Runtime behavior derives eligibility. These are documentation/runtime differences, not a reason to introduce extra owner categories.

## Pre-Acceptance Loop and Convergence

Actual R3 path:

```text
Generation
  -> Node verification: npm test -- --runInBand
  -> backendBuild FAIL (missing script), customerTests NOT_PRESENT
  -> manually authored id/owner/summary finding
  -X-> Stage-6 failureOwner lookup (None)
  -> BLOCKED, zero repair rounds, summarized evidence [{}]
```

Current production support for:

```text
Generate -> Build/Runtime -> Canonical Finding -> Repair -> Rebuild -> Revalidate
```

is **NO for a complete initial Stage-2 loop**. Stage 2 does not emit the required findings, and the initial collector has no Stage-2 argument. At the router level a correctly constructed customer finding with `obligationId: null` is already eligible; [revalidation_status_findings][Revalidation] even creates build/runtime findings with null obligation IDs.

There is a further consequential execution gap. [default_revalidator][Default] returns build/runtime/Stage-3/4/5 PASS and an empty findings list without running any command. `run_bounded_repair()` selects it when no callback is provided, and the [CLI][RepairCLI] does not supply a callback. `validate_revalidation()` checks only shape/status values. A field-only correction could therefore allow a subsequent repair to receive synthetic revalidation PASS.

The [repair tests][RepairTests] supply MockProvider and SequenceRevalidator. Their dependency/port-config examples use a helper with a Stage-3 obligation, then return supplied statuses. They verify controller mechanics, not a real Stage-2 failure flowing through independently executed revalidation. The previous implementation report's stronger claim is not established by this production path.

Finding identity today:
- Stage 3: `stage3:<obligationId>`.
- Stage 4: `stage4:<obligationId>`.
- Stage 5: `stage5-visual:<code>:<position>` or diversity equivalent; ordering affects identity.
- Build/runtime after repair: `revalidation:build` and `revalidation:runtime`.

R3's `id` is never read as `findingId`. Revalidation uses other IDs, and `regressionsIntroduced` compares findingId sets. Even a corrected field alone would not align the initial build finding with `revalidation:build`. Current completion depends on all revalidated findings disappearing, not on the agent's findingsAddressed claim. Aggregate fallback findings can also duplicate detailed findings.

A stable stage/check identity shared by initial verification and revalidation is sufficient. For a Python/Java/Node build failure, rerun the same independent check against repaired source; only its successful verification removes that finding. Source edits or the repair agent saying FIXED do not resolve it. Later required acceptance gates must still execute and pass before final success.

The synthetic default was not reached in R3 because routing stopped first. It is an additional code-proven closure gap, not a third cause of the observed R3 failure chain. Likewise the reachability limitation above is not the missing-test trigger. Both limit what a future benchmark may truthfully claim.

## Minimal Shared Contract

Recommended flow:

```text
Stage 2 Build/Runtime --+
Stage 3 API -----------+
Stage 4 Browser -------+--> Canonical Finding --> Ownership Router --> Stage 6
Stage 5 Visual --------+
                         independent revalidation emits the same contract
```

Use a single constructor, not successive compatibility adapters. Retain the current canonical vocabulary where useful.

| Core required | Purpose |
| --- | --- |
| findingId | Stable issue/check identity across revalidation |
| stage | Producing layer/check context |
| failureOwner | One validated owner enum; determines routing |
| expectedResult | What the check was required to establish |
| actualResult | Concise observed failure, including exit/status context |
| evidenceRefs | References to preserved command/acceptance/browser/visual evidence; require evidence for a failure |

Optional layer context: `obligationId`, `sourceRequirementIds`, and a concise `evidenceSummary`. Null/omitted obligation IDs and empty requirement lists are valid before acceptance and for unlinked visual findings. If execution fails before ordinary logs exist, capture the diagnostic in a referenced result artifact.

No separate repairEligibility, finding status, business category, or generic metadata object is needed for this unresolved-finding handoff. Producers decide which failures are blocking under existing gates. Stage 6 derives eligibility only from the validated owner. Retain CUSTOMER_CODE/CUSTOMER_UI, ACCEPTANCE_ADAPTER, FRAMEWORK, ENVIRONMENT, and DELIVERY where applicable. A customer runtime configuration defect uses CUSTOMER_CODE; an unavailable host runtime uses ENVIRONMENT.

Build/test/runtime logs, API interactions and persistence facts, browser screenshots/network/console captures, and visual measurements remain in original artifacts. Simple references plus expected/actual summaries allow Stage 6 to pass evidence to repair without an evidence ontology. Preserve full evidence separately when prompt excerpts are bounded.

Reject malformed core fields before provider invocation, with a precise contract error and preserved original record. Do not silently strip a failure into `{}`. Acceptance linkage must remain optional. Nothing requires changing obligations or inventing acceptance IDs.

## Cross-Stack Verification Policy

[Current verifier and test phase][Build] distinguish stacks as follows.

| Stack | Backend detection | Dependency install | Syntax/build verification | Customer tests present | Customer tests absent | Build can pass without tests? |
| --- | --- | --- | --- | --- | --- | --- |
| Python | Recognized metadata files in backend/ | Temporary venv; pip install requirements.txt and requirements-dev.txt when present | compileall; no package build | pytest only when tests/ contains Python and pytest is declared; failure fails build | customerTestStatus NOT_PRESENT; separate test phase NOT_PRESENT | YES if prerequisite checks pass |
| Maven/Java | backend/pom.xml | Delegated to mvn test lifecycle | mvn test compilation/test phases; no mvn package here | mvn test, then again in run_customer_tests | If command exits 0 with zero tests, backend PASS and separate customerTests PASS/count 1 | YES on successful command; no explicit NOT_PRESENT label |
| Node.js | backend/package.json exists | None in verify_backend_build | Unconditional npm test -- --runInBand; no separate build/syntax check | Test command run there and npm test again in separate phase | Backend FAIL; separate phase skips undeclared script and reports NOT_PRESENT | NO for absent test script under current policy |

Python caveats matter: metadata detection includes pyproject/Pipfile/locks, but installation only reads requirements files. Tests outside tests/ are not detected. Existing tests without declared pytest yield UNSUPPORTED_BUILD_SYSTEM in customerTestStatus while the build can still PASS, and the separate test phase skips them. This is the actual implementation, not a claim of complete Python toolchain coverage.

Maven caveat: the framework does not inspect discovered test counts or plugin configuration. It takes the command's exit code. A successful zero-test command is reported PASS, and count is the number of command results, not test cases. Project/plugin rules can instead make zero tests fail. No Maven command was executed in this diagnosis.

For the required machine-style line “Maven Backend May Pass With Customer Tests NOT_PRESENT”, the literal current-result answer is **NO**: an existing Maven backend always adds a test-command result. This must not be confused with “Maven can pass with zero tests”, whose answer is **YES**. The Node/Python distinction is about absence as a build blocker; test-count/label consistency is separately imperfect.

### Node Verdict and Counter-Evidence

Verdict: **MISSING_NPM_TEST_SHOULD_BE_NOT_PRESENT**.

The decisive runtime contradiction is within the same R3 [Stage-2 result][R3Checks]: backendBuild FAIL for an absent script, customerTests NOT_PRESENT/count 0. The backend path never parses scripts; [run_customer_tests][CustomerTests] does parse package.json and skips an undeclared test script.

The R3 [package.json][Package] declares only `start: node src/index.js`; no test or build script exists. Its Dockerfile installs dependencies, but that is separate runtime-build evidence, not a step performed by verify_backend_build.

Evidence against an unconditional test requirement:
- [Generation discipline][Discipline] says to run backend/frontend build/tests “when present”.
- The generation result schema permits customerTests NOT_PRESENT, and Stage 2's overall gate explicitly accepts it.
- [Python absence regression][PythonTest] explicitly expects a valid backend without tests to PASS.
- The Stage-2 implementation report says customer tests execute when present and customer unit tests alone do not grant acceptance.
- The R3 requirements contain no requirement for a unit-test suite or an npm test script.

Counter-evidence was considered: [completion_checklist][Checklist] says “Backend build/tests pass when a backend exists” (and similarly for frontend), and the architecture groups build/test in one bullet. This is stronger-sounding wording, but it does not specify a required test-suite creation invariant or an npm test command. Reading it as an unconditional test-existence requirement conflicts with the explicit NOT_PRESENT gate, the generation discipline, Python regression, and the Node test-phase implementation. The [existing Node regression][NodeTest] verifies routing for a package that already declares a test script; it provides no evidence that absence should fail.

Thus this is an accidental verifier-policy inconsistency, not a proven customer violation. “Missing npm test” was an unnecessary repair trigger. It says nothing about whether the rest of R3 satisfies business acceptance.

Declared failure remains failure:
- No test script: record NOT_PRESENT, then still require dependency/build or syntax validation and runtime validation.
- Declared passing test: run it and record its real result.
- Declared failing suite: FAIL.
- Declared default placeholder `echo "Error: no test specified" && exit 1`: FAIL because it is a declared unsuccessful command. Do not special-case it into NOT_PRESENT or manufacture a successful no-op.
- A declared script using another runner must not receive an unconditional Jest-style `--runInBand` flag.

Separating tests from build is not permission to return PASS after merely skipping npm test. The Node verifier currently lacks its own dependency and syntax/build check. The bounded correction must perform those steps, using declared project build metadata or valid syntax verification for a directly executable JavaScript backend; unsupported build systems must remain explicit. Declared test failures, dependency failures, compiler errors, and runtime failures remain blocking. Independent Stage 3/4 acceptance is still required; customer unit tests provide supporting evidence only.

No Master Prompt change is recommended from this sample.

## Ordered Bounded Corrections

1. **FIX_STAGE2_TO_STAGE6_CANONICAL_FINDING_HANDOFF**  
   Establish one small shared constructor/validator. Make Stage-2 check failures emit it directly, and converge Stage-3/4/5 repair-finding emission on the same model while retaining native acceptance/evidence results. Keep optional real acceptance links, preserve evidence references and stable check IDs, validate ownership, and reject manual field reshaping. At the existing repair boundary require and bind actual independent revalidation; the default synthetic PASS must not be a production success path. This is necessary to prove the requested pre-acceptance loop, not a new stage or general orchestrator.

2. **ALIGN_NODE_CUSTOMER_TEST_ABSENCE_WITH_GENERIC_BUILD_VERIFICATION_POLICY**  
   Parse package metadata once for the relevant check decisions; separate dependency/build/syntax verification from declared customer-test execution. Missing script means NOT_PRESENT only for tests. Keep real declared failures, runtime gates and later independent acceptance intact. Remove unconditional runner-specific arguments. No Node-specific repair semantics.

Fix handoff first because the next genuine Python/Java/Node dependency/build/runtime failure still needs a valid repair route even when this Node false failure is removed. The two corrections have separate concerns and regression sets. The live-revalidation and evidence deficiencies identified here are constraints on claiming handoff closure; a field-renaming patch alone is insufficient.

Both corrections make sense in another domain: the shared finding model is stack-neutral, while Node metadata interpretation is an ordinary technology-specific verifier concern with no business semantics. A Python or Java customer uses the same router, evidence references and optional linkage.

Explicitly reject:
- `owner ?? failureOwner ?? classification` or `message ?? summary ?? error` compatibility fallbacks.
- Special Stage-2 remapping branches inside the router.
- Custom Print rules, Node business/repair rules, fake obligation IDs, second canonical schemas.
- A large typed evidence ontology or endpoint/response/role/DTO DSL.
- Changing acceptance truth, weakening declared failures, editing R3 findings, adding a dummy npm test, or continuing R3.
- Another Stage 2.x layer or broad “FIX_R3” architecture project.

After both fixes and focused regressions, a future benchmark must use a fresh lineage. This diagnosis authorizes no restart and makes no claim that R3 would pass after these corrections.

## Future Regression Requirements

No tests were implemented or executed in this diagnosis. Review of existing tests is not reported as a new regression pass.

Handoff tests should cover:
- Real Stage-2 customer build failure -> canonical finding -> exactly one repair round -> independent rebuild on changed customer source.
- Real Stage-2 runtime failure -> canonical finding -> customer configuration repair -> independently verified restart.
- Stage-3, Stage-4 and Stage-5 customer findings consumed through the same canonical contract.
- Non-customer findings and malformed core fields consume zero repair budget and preserve useful diagnostics.
- A pre-acceptance failure with no obligation ID and no fabricated requirement IDs.
- Full evidence-reference preservation, including top-level visual screenshot links and build logs.
- Stable finding identity across initial and post-repair checks; no duplicate fallback finding for an already accounted check.
- Visual adapter BLOCKED and Stage-3 runtime ownership preserved as actual owners.
- Missing real revalidation cannot grant PASS; claimed repair success cannot replace executed check/acceptance evidence.

Node policy tests should cover:
- No test script: dependencies/syntax or build verified; tests NOT_PRESENT.
- Declared passing and declared failing scripts.
- Default failing placeholder remains FAIL.
- Build failure independent of tests; runtime failure independent of tests.
- Declared runner arguments respected, without forced --runInBand.

## Required Conclusions

The “can carry” statements below describe the shared contract's capability with evidence references. The current implementation has the evidence-retention gaps described above; it does not already expose generic evidenceRefs. The direct router supports null-linked customer findings, but automatic initial Stage-2 production and complete live revalidation do not.

```text
Stage 2 Finding Shape = R3_MANUAL_{id,owner,severity,summary,evidence,source}; PRODUCTION_STAGE2_EMITS_CHECK_RESULTS_ONLY
Stage 6 Expected Finding Shape = {findingId,stage,failureOwner,expectedResult,actualResult,optional_acceptance_links,recognized_evidence}
Stage 2 Uses Canonical Stage 6 Finding Contract = NO
Stage 3 Uses Canonical Stage 6 Finding Contract = PARTIAL
Stage 4 Uses Canonical Stage 6 Finding Contract = PARTIAL
Stage 5 Uses Canonical Stage 6 Finding Contract = PARTIAL
Effective Canonical Finding Model Count = 2
Pre-Acceptance Findings Supported Without Fake Obligation IDs = YES
Finding Handoff Defect = YES

Generated R3 Backend Stack = NODE / EXPRESS / SQLITE
Node package.json Declared Test Script = NO
Current Node Verifier Requires npm test When Script Missing = YES
Python Backend May Pass With Customer Tests NOT_PRESENT = YES
Maven Backend May Pass With Customer Tests NOT_PRESENT = NO
Node Backend May Pass With Customer Tests NOT_PRESENT = NO
Cross-Stack Missing-Test Policy Consistent = NO
Node Missing-Test Policy Verdict = MISSING_NPM_TEST_SHOULD_BE_NOT_PRESENT
Node Test Policy Defect = YES

R3 First Customer Verification Finding = BACKEND_BUILD_FAIL_FROM_UNDECLARED_NPM_TEST; VERIFIER_POLICY_ERROR_NOT_PROVEN_CUSTOMER_DEFECT
R3 Repair Handoff Reached Stage 6 = YES
R3 Repair Invocation Began = NO
First Contract Divergence = STAGE2_AD_HOC_JSON_AT_MANUAL_BENCHMARK_HANDOFF
Finding Handoff Root Cause = MISSING_INITIAL_STAGE2_CANONICAL_PRODUCER_AND_SHARED_VALIDATED_CONTRACT
Finding Handoff Is Domain-Specific = NO
Finding Handoff Is Node-Business-Specific = NO

Recommended Canonical Finding Models = 1
Stage 2 Requires Separate Repair Finding Schema = NO
Stage 3 Requires Separate Repair Finding Schema = NO
Stage 4 Requires Separate Repair Finding Schema = NO
Stage 5 Requires Separate Repair Finding Schema = NO
Fake Obligation IDs Required For Pre-Acceptance Findings = NO
Compatibility Alias Layer Recommended = NO
Domain-Specific Finding Rules Recommended = 0

Canonical Finding Can Carry Stage 2 Build/Runtime Evidence = YES
Canonical Finding Can Carry Stage 3 API Evidence = YES
Canonical Finding Can Carry Stage 4 Browser Evidence = YES
Canonical Finding Can Carry Stage 5 Visual Evidence = YES
Large Typed Evidence Ontology Required = NO

Repair Eligibility Stored Or Derived = DERIVED
Recommended Repair Eligibility Authority = STAGE6_ROUTER_USING_SHARED_VALIDATED_FAILURE_OWNER
Customer-Owned Pre-Acceptance Findings Can Route To Stage 6 = YES
Non-Customer Findings Consume Repair Budget = NO

Finding Handoff Defect = YES
Node Test Policy Defect = YES
R3 Exposed Independent Defect Count = 2

Framework Functional Changes During Diagnosis = 0
Customer Changes During Diagnosis = 0
Requirements Changes During Diagnosis = 0
Acceptance Artifact Changes During Diagnosis = 0
Codex Agent Invocations During Diagnosis = 0
Benchmark Attempts During Diagnosis = 0
R3 Historical Evidence Mutated = NO

Second Canonical Finding Model Proposed = NO
Stage-2 Field Alias Compatibility Layer Proposed = NO
Custom Print-Specific Rules Proposed = 0
Node-Specific Repair Semantics Proposed = NO
Fake Acceptance Obligation Mapping Proposed = NO
Endpoint/Response/Role/DTO DSL Proposed = NO
Evidence Ontology Expansion Proposed = NO

Finding Handoff Diagnosis Confidence = HIGH
Node Test Policy Diagnosis Confidence = HIGH
```

Confidence is high for the observed handoff and policy conclusions because the preserved inputs/results, production code and pure helper evaluation agree. No claim is made about successful real repair, customer acceptance, complete HTTP readiness, or future benchmark outcome. R3 remains BLOCKED historical evidence.

## Immutability and Artifacts

Before/after fingerprints cover 628 existing repository files (excluding run trees, dependencies, build outputs, caches and these two new diagnosis outputs), all 11 files in the R3 run directory, and 21 customer source/config/result files with dependencies/build outputs excluded. The external Stage-2 result is separately hash-checked. No existing file in these sets changed.

Preserved SHA-256 evidence:
- R3 requirements: `f98c79c2d229472e5150804286e94fbf74c07f78f637463c079142e9455af444`.
- R3 initial findings: `5441f6fe4d9305d3aa50a0d736fd5ce466cc61e7a18a57913f1834ead997baf6`.
- R3 bounded repair result: `e2722c71b663df946350eee83ea3a08f195906b647f6878ec8ed289e356a4062`.
- R3 independent Stage-2 result: `d8ccc77966bbc381e4d9c65a3f4d0f0abdc8fe3166d31f24345b0eb49fe92688`.

Machine diagnosis: [stage2-stage6-canonical-finding-handoff-and-node-test-policy-diagnosis.json](/Users/liuchenghan/Developer/canonical-business-template-blackbox/stage2-stage6-canonical-finding-handoff-and-node-test-policy-diagnosis.json).

Only this report and that machine artifact were created. The forbidden legacy repository was not accessed.

[R3Checks]: /Users/liuchenghan/Developer/canonical-workflow-blackbox-customers/black-box-agentic-v1-clean-e2e-benchmark-custom-print-r3-20260904T163000/stage2-generation-result.json
[R3Repair]: /Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/black-box-agentic-v1-clean-e2e-benchmark-custom-print-r3-20260904T163000/stage6/bounded-repair-result.json
[R3Report]: /Users/liuchenghan/Developer/canonical-business-template-blackbox/BLACK_BOX_AGENTIC_V1_CUSTOM_PRINT_R3_CLEAN_END_TO_END_BENCHMARK_REPORT.md
[Package]: /Users/liuchenghan/Developer/canonical-workflow-blackbox-customers/black-box-agentic-v1-clean-e2e-benchmark-custom-print-r3-20260904T163000/customer/backend/package.json:6
[S2Result]: /Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/generation/provider/boundary.py:605
[S2CLI]: /Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/generation/executor.py:71
[Runtime]: /Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/generation/provider/boundary.py:513
[Collector]: /Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/repair/bounded_repair.py:106
[Summary]: /Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/repair/bounded_repair.py:197
[Models]: /Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/models.py:33
[S3]: /Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/backend_acceptance/backend_acceptance.py:227
[S4]: /Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/browser_acceptance/browser_acceptance.py:317
[Visual]: /Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/visual_qa/visual_qa.py:74
[Diversity]: /Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/ui_diversity/ui_diversity.py:125
[Revalidation]: /Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/repair/bounded_repair.py:364
[Default]: /Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/repair/bounded_repair.py:341
[RepairCLI]: /Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/repair/bounded_repair.py:540
[RepairTests]: /Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/repair/tests/test_bounded_repair.py:94
[Build]: /Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/generation/provider/boundary.py:400
[CustomerTests]: /Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/generation/provider/boundary.py:495
[Discipline]: /Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/generation/prompts/generation-discipline-v1.md:12
[PythonTest]: /Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/generation/tests/test_backend_build_verifier.py:118
[Checklist]: /Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/generation/prompt_compiler.py:151
[NodeTest]: /Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/generation/tests/test_backend_build_verifier.py:150

STAGE 2→6 CANONICAL FINDING HANDOFF AND NODE TEST POLICY DIAGNOSIS COMPLETE
