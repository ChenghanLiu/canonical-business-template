# Stage 1/3 Evidence Routing Contract Diagnosis

## Immediate Answers

1. **Conflict:** `ACC-020` is the primary responsive/UI conflict; `ACC-002` and `ACC-018` are related frozen conflicts.
2. **Source:** `REQ-020`, with related `REQ-002` and `REQ-018`, in A2 `java-spring-boot-stable-track-benchmark-a2-20260905T031546Z`.
3. **Frozen assignment:** ACC-020 = `[BACKEND_API, BROWSER, PERSISTENCE, VISUAL]`; ACC-002 = `[BACKEND_API, BROWSER]`; ACC-018 = `[BACKEND_API, BROWSER, PERSISTENCE, AUTHORIZATION]`.
4. **Actual behavior:** ACC-020 requires viewport geometry, visible/readable controls, loading/empty/error presentation, field feedback and retained input. It combines browser-functional and visual observations, not an independent backend outcome.
5. **Stage-3 selection:** REQUIRED plus either BACKEND_API or PERSISTENCE selects ACC-020. The selector accepts any backend/strength marker or nonempty sideEffects. [E12](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/backend_acceptance/backend_acceptance.py:70)
6. **Backend proof:** NO for the complete ACC-020 obligation. HTTP data cannot establish rendered geometry or UI state. ACC-002 has a legitimate API session-invalidation component, but backend-only observations cannot prove its whole browser workflow.
7. **Browser proof:** YES in capability for ACC-020 through real actions, DOM/layout observations and rendered states. A2's existing executable is only PARTIAL current coverage: unexecuted, with an explicit expected-network-fault contract blocker. [E21](/Users/liuchenghan/Developer/canonical-workflow-blackbox-customers/java-spring-boot-stable-track-benchmark-a2-20260905T031546Z/acceptance-adapters/browser.cjs:25)
8. **Visual proof:** PARTIAL. Geometry and feedback appearance are observable, but Stage-5 QA alone cannot prove all loading/empty/error/retry behavior or replace Stage 4. [E23](/Users/liuchenghan/Developer/canonical-workflow-blackbox-customers/java-spring-boot-stable-track-benchmark-a2-20260905T031546Z/acceptance-adapters/visual.cjs:13)
9. **Atomic:** NO. Geometry, UI states and field feedback remain one outcome; only certain punctuation/then delimiters are split.
10. **Multi-modal:** PARTIAL. Multiple tokens and Stage-3/4 accounting exist; global all-stage PASS is required. There is no complete obligation-level modality reducer or required-VISUAL coverage join.
11. **Backend fallback:** YES, stronger than fallback: every compiled obligation begins with BACKEND_API. [E06](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/compiler.py:167)
12. **Post-freeze reclassification:** NO NLP routing in Stage 3/4/5. Stage 5 does not consume the plan at all; that is a missing connection, not a text classifier.
13. **Duplicated state:** No competing backendRequired booleans and no A2 plan/matrix/manifest drift. YES to independently supplied visual scope/requirement strength (`responsiveRequired`), outside Stage-1 freeze and able to contradict it. This did not cause A2's first wrong backend assignment.
14. **API adapter:** Correct to refuse fabricated backend proof. A2 API Adapter Defect = NO for this refusal, not a blanket live certification of its code.
15. **First routing divergence:** `compiler.evidence_for`, line 174, unconditionally inserts BACKEND_API before freeze. Earlier insufficient splitting at lines 167/207 leaves the compound obligation intact.
16. **Primary root cause:** `BACKEND_EVIDENCE_DEFAULT_FALLBACK_TOO_BROAD` (choice C). Misclassification, incomplete atomization, Stage-3 strength/modality conflation and missing semantic validation are secondary.
17. **Generic defect:** YES. Synthetic, non-customer-specific requirements reproduce it. It is not Java/domain/provider dependent.
18. **Smallest coherent correction:** Pre-freeze atomic obligations with explicit, truthful evidence modalities; unknown semantics fail closed; Stage 3/4/5 consume that one routing contract. Preserve strength requirements and all source behavior.
19. **Salvage A2:** NO. Preserve its invalid-but-frozen contract and historical evidence. A later integration proof must start a fresh Stage-1 lineage.
20. **One next task:** `FIX_ACCEPTANCE_EVIDENCE_MODALITY_AND_STAGE_ROUTING_CONTRACT`. Diagnosis only; not implemented.

## Scope And Evidence

Only the active repository `/Users/liuchenghan/Developer/canonical-business-template-blackbox` was used as framework workspace. A2 frozen inputs and its customer-side adapter package were inspected read-only. The forbidden legacy repository was not accessed. No Codex command, customer runtime, browser acceptance, repair, delivery or benchmark was invoked.

The authoritative A2 report records passing Maven test/package, frontend build, seven unique customer tests and Docker startup/cleanup. Stage 3 through Stage 7 never executed. Zero customer findings before functional acceptance is not business correctness. Backend/frontend HTTP reachability remains **NOT_PROVEN**, separate from this routing diagnosis. Provider migration is closed and was not reopened. [E01](/Users/liuchenghan/Developer/canonical-business-template-blackbox/BLACK_BOX_AGENTIC_V1_GENERAL_CODEX_SWITCH_AND_JAVA_SPRING_BOOT_BENCHMARK_A2_REPORT.md) [E28](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/java-spring-boot-stable-track-benchmark-a2-20260905T031546Z/first-blocker.json)

Current code was inspected directly. Read-only in-memory compilation reproduces the **entire A2 plan and matrix exactly**, confirms their frozen canonical hashes, and reproduces the 20 backend/19 browser selections. Generated API/browser manifest ID sets match those selectors. No historical artifact was rewritten to obtain these comparisons.

## Exact A2 Trace

### ACC-020 / REQ-020

Source document line 36, section Browser Presentation:

> Member and Staff must view a responsive UI at desktop 1440x900, medium 1024x768, and mobile 390x844 viewports without page-level horizontal overflow, clipped form labels, overlapping primary controls, or hidden primary actions. Catalog and request screens must show explicit loading, empty-result, and request-error states, and validation failures must display readable field-level messages without discarding the entered piece label.

Frozen title: Member and Staff must view a responsive UI at desktop 1440x900, medium 1024x768, and mobil...

Frozen `action` equals the full source text above, without atomic decomposition.

Frozen `expectedResult`:

> The user-facing experience presents the required UI behavior with acceptable visual quality.

Frozen actor = `member and staff must`; criticality = REQUIRED; preconditions = []; negativeCase = false; negativeCaseType = empty; sideEffects = []; ambiguityRefs = [].

Coverage entry:
```json
{
  "obligationId": "ACC-020",
  "evidenceRequirements": [
    "BACKEND_API",
    "BROWSER",
    "PERSISTENCE",
    "VISUAL"
  ],
  "criticality": "REQUIRED"
}
```

Semantics that should remain independently accountable:

| Required observation | Truthful path | Why backend alone cannot prove it |
| --- | --- | --- |
| No page-level overflow at 1440x900, 1024x768, 390x844 | Browser geometry / visual evaluation | HTTP has no rendered document width |
| No clipped labels, overlapping controls or hidden primary actions | Browser DOM and screenshots / visual evaluation | HTTP does not contain actual layout or visibility |
| Explicit loading, empty and request-error states | Functional browser acceptance | Requires observing UI under controlled data/transport conditions |
| Readable field messages with entered label retained | Functional browser acceptance, visual support for readability | Component/input state is not backend persistence |

`PERSISTENCE` is inferred by substring scanning of `state` in presentation `states`; it does not establish a durable business-state requirement. `BACKEND_API` is inserted regardless of these semantics. The actor parser's extra `must` and generic expected-result sentence are also observable compiler artifacts, but neither is needed to explain the backend assignment. [E02](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/java-spring-boot-stable-track-benchmark-a2-20260905T031546Z/requirements/ceramics-studio-firing-queue-requirements.md:36) [E03](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/java-spring-boot-stable-track-benchmark-a2-20260905T031546Z/stage1/black-box-acceptance-plan-v1.json) [E04](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/java-spring-boot-stable-track-benchmark-a2-20260905T031546Z/stage1/requirement-coverage-matrix.json) [E06](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/compiler.py:167)

### ACC-002 / REQ-002

Source line 6, section Accounts:

> Member and Staff must logout from the browser and lose access to protected data until another successful login, including after refreshing the browser.

Frozen action equals the source. Frozen title: Member and Staff must logout from the browser and lose access to protected data until anot...

Frozen expectedResult: The requested business action succeeds and the observable business state matches the requirement.

Evidence = `[BACKEND_API, BROWSER]`. Actor = `member and staff`; REQUIRED; negativeCase false; sideEffects []; preconditions []; ambiguityRefs []. Coverage maps REQ-002 to only ACC-002 with exactly those evidence tokens.

This is genuinely cross-layer: session invalidation/protected API denial is backend-observable; clicking Logout, direct protected navigation and refresh rendering are browser-observable. Two independently meaningful outcomes fit existing atomic accounting more clearly than forcing each stage to PASS the same complete workflow. No recommendation removes the API invalidation check. [E03](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/java-spring-boot-stable-track-benchmark-a2-20260905T031546Z/stage1/black-box-acceptance-plan-v1.json) [E20](/Users/liuchenghan/Developer/canonical-workflow-blackbox-customers/java-spring-boot-stable-track-benchmark-a2-20260905T031546Z/acceptance-adapters/api.cjs:14) [E21](/Users/liuchenghan/Developer/canonical-workflow-blackbox-customers/java-spring-boot-stable-track-benchmark-a2-20260905T031546Z/acceptance-adapters/browser.cjs:25)

### ACC-018 / REQ-018

Source line 31, section Access, Navigation, And Persistence:

> Member and Staff must see explicit browser navigation destinations after login: MEMBER sees Firing Programs and My Requests, while STAFF sees Firing Programs and Work Queue. Only STAFF sees program creation, editing, and deletion controls and request status-transition controls. Only MEMBER sees request submission and own-request cancellation controls, with cancellation available only for QUEUED requests. Both roles see Logout, and navigation must reach the corresponding served business screen.

Frozen action equals the source. Frozen title: Member and Staff must see explicit browser navigation destinations after login: MEMBER see...

Frozen expectedResult: The requested business action succeeds and the observable business state matches the requirement.

Evidence = `[BACKEND_API, BROWSER, PERSISTENCE, AUTHORIZATION]`. Actor = `member and staff`; REQUIRED; negativeCase false; sideEffects []; preconditions []; ambiguityRefs []. Coverage maps REQ-018 to only ACC-018 with exactly those tokens.

These are rendered destination/control-visibility assertions conditional on role and request status. Backend authorization is necessary elsewhere in the full requirements but is not a substitute for these visibility/navigation observations. Words describing status/cancellation controls trigger persistence classification without requiring this navigation test to mutate persisted state. [E03](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/java-spring-boot-stable-track-benchmark-a2-20260905T031546Z/stage1/black-box-acceptance-plan-v1.json) [E04](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/java-spring-boot-stable-track-benchmark-a2-20260905T031546Z/stage1/requirement-coverage-matrix.json) [E26](/Users/liuchenghan/Developer/canonical-workflow-blackbox-customers/java-spring-boot-stable-track-benchmark-a2-20260905T031546Z/acceptance-adapters/obligation-map.json)

### Frozen Identity

- Requirements file SHA-256: `ffe0f3914d420f00c86150c57620f53d48d4373efe675fc0565e2d08d5ff30e0`.
- Acceptance Plan file SHA-256: `c5da8b2b00ba61b063d99590edfe52a16a0fc282dff6f58fdde09b116cb510fb`.
- Acceptance Plan canonical-object hash: `a97bb09c7412be6d72e3a7a5a4aeb86cb546108d15ea4ef39cb776cec7e450ea`.
- Coverage matrix canonical-object hash: `623d4d89df5bd3a51f7ace3b6331b68958bc6052643225ad75712b30744c3402`.
- Freeze status PASS; 20 required sources/20 obligations; 20 backend, 19 browser, 1 visual; zero recorded blocking ambiguities/unaccounted source IDs.

File hashes and canonical-object hashes are different algorithms over different representations; they must not be compared as though identical. These successful integrity/accounting checks preserve the bad semantic assignment rather than validating its observability. [E05](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/java-spring-boot-stable-track-benchmark-a2-20260905T031546Z/stage1/acceptance-plan-freeze-manifest.json) [E11](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/freeze.py:22) [E35](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/java-spring-boot-stable-track-benchmark-a2-20260905T031546Z/stage1/accounting.json)

## Actual Routing Contract

The implemented model is **multiple evidenceRequirements plus derived selectors**, with additional Stage-5 scope outside the plan. The dataclass and YAML controlled-values file agree on the six existing tokens. The YAML is descriptive; the actual compiler quality path calls Python validation, not a semantic classifier generated from that YAML.

The conceptual architecture documents show `backendApiRequired`, `browserRequired`, `visualRequired` and `persistenceRequired`. Those are **not actual production obligation fields**. The UI brief's similarly named local variables are derived from the plan and affect design text, not stage selection. Do not invent a duplicated backend boolean as A2's cause. [E07](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/models.py:50) [E08](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/schemas/black-box-acceptance-plan-v1.schema.yaml:21) [E33](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/generation/ui_brief.py:46) [E34](/Users/liuchenghan/Developer/canonical-business-template-blackbox/BLACK_BOX_AGENTIC_V1_ACCEPTANCE_MODEL.md:3)

| Actual field | Producer | Consumer | Required / optional | Authority / freeze |
| --- | --- | --- | --- | --- |
| `acceptanceObligations[].evidenceRequirements` | compiler.evidence_for -> compile_obligations | Stage 3/4 selectors and validators; coverage; UI brief | Required dataclass argument and nonempty executable obligation quality check | Primary declared evidence list; YES: acceptancePlanHash |
| `acceptanceObligations[].criticality` | SourceRequirement.classification -> compiler | Stage 3/4 required_only selectors; quality | Dataclass default REQUIRED; quality requires valid value | Authoritative required/optional participation; YES |
| `acceptanceObligations[].sideEffects` | compiler.side_effects | Stage 3 selector independently ORs nonempty list; evidence strength; quality | Optional, default [] | Frozen semantic content and additional effective Stage-3 routing input; YES |
| `acceptanceObligations[].negativeCase` | compiler.is_negative | Stage 3/4 evidence validation; quality | Optional, default false | Evidence-strength input, not independent selector; YES |
| `acceptanceObligations[].negativeCaseType` | compiler.negative_type | Descriptive negative type; adapters | Optional, default empty | Metadata, not stage selector; YES |
| `acceptanceObligations[].actor / action / expectedResult / preconditions` | compiler.detect_actor / fragments / generic expected text / preconditions_for | Pre-freeze evidence_for uses actor/action; adapters implement actions; result validators carry expectedResult | Dataclass constructor fields; quality explicitly checks nonempty REQUIRED expectedResult | Frozen behavior truth; NOT post-freeze NLP selector inputs; YES |
| `acceptanceObligations[].obligationId / sourceRequirementIds` | compiler.stable_id and source mapping | Manifest exact-ID checks, stage result accounting, canonical findings, coverage | Required and validated | Identity/provenance; YES |
| `sourceRequirements[].classification / text / provenance` | extract_source_requirements | compiler and coverage quality | Constructor fields | Raw requirement authority and source trace; YES |
| `ambiguities[].blocking / acceptanceObligations[].ambiguityRefs` | compiler ambiguity checks / dataclass default | quality gate uses blocking ambiguities; ambiguityRefs defaults [] | blocking default true; ambiguityRefs optional | Freeze gate, not evidence classifier; YES |
| `sourceToObligations[requirementId][].evidenceRequirements / criticality` | build_coverage_matrix | Reporting joins by obligation ID; freeze hash | Emitted by compiler | Derived COPY, not independent selector; YES: coverageMatrixHash |
| `coverageSummary.*EvidenceCount / stage1 accounting backendObligationCount / browserObligationCount` | build_summary / benchmark selectors | Reporting | Derived output | Counts, not routing authority; Plan summary YES; auxiliary accounting is historical output |
| `acceptancePlanHash / coverageMatrixHash / requirementsHash / status` | freeze_manifest | RealAcceptanceRevalidator checks PASS and canonical plan/matrix hashes | Emitted; revalidator requires valid plan/matrix identity | Integrity, not semantic validity; Manifest retained as protected artifact |
| `api.json / browser.json coveredObligationIds` | Customer-specific adapter generator | Manifest validators against deterministic selected IDs | All and only selected required IDs must be covered | Derived executable coverage claim, cannot override selection; Not Stage-1 frozen; fingerprint-protected when real context initializes |
| `visual-rules.json responsiveRequired` | Run-local adapter-generation prompt/package | evaluate_page catastrophic mobile severity branch | Optional; defaults false | Independent visual requirement-strength input, not derived from frozen plan by production runner; Not Stage-1 frozen; protected at context initialization |
| `visual.json command / visual evidence pages[] / viewportSet / screenshotRefs` | Generated visual adapter and real collector | run_visual_qa / evaluate_visual_evidence / revalidator screenshot gate | Command required; revalidator requires pages and existing screenshots for PASS | Independent executed visual scope; Adapter protected later; evidence is runtime output |
| `context.json visualAdapter / visualRules / diversityRequired / diversityAdapter` | Generated acceptance context | RealAcceptanceRevalidator | visual paths required; diversityRequired optional; diversityAdapter conditional | Stage-5 execution/configuration authority outside Stage-1 plan; Protected at real context initialization |
| `ui_design_brief local visual_required / auth_required / browser_required` | generate_ui_design_brief | UI brief generation only | Derived locals | Not persisted independent stage flags; Brief separately hashed as generation input |

The companion JSON includes further per-field caveats and exact A2 copies.

### Stage 1

`extract_source_requirements` makes one source record per non-heading line. `compile_obligations` intends atomic outcomes, but `split_actions` splits only `then`, `and then` and semicolons. It does not separate ordinary conjunctions or sentences by independently observable facts.

Evidence assignment is deterministic regex/substrings, **not LLM-assisted**. The assignment starts with BACKEND_API, then adds browser/strength/visual tokens. No comment or contract explains a semantic reason for the universal backend default. The code demonstrates a baseline-plus-additions approach; historical author intent beyond that is not established.

The quality gate validates identifiers, source coverage, known nonempty evidence, expected-result presence, negative/side-effect strength and blocked ambiguities. It does not validate atomicity or whether the assigned modality can observe the outcome. Known vague phrases and missing action markers can fail closed, but actionable yet unclassified semantics can silently freeze as backend-only. [E06](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/compiler.py:167) [E09](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/quality.py:28)

### Stage 3

Selection is:
```text
criticality == REQUIRED
AND (
  evidenceRequirements intersects
    {BACKEND_API, PERSISTENCE, AUTHORIZATION, NEGATIVE_BEHAVIOR}
  OR sideEffects is nonempty
)
```

No natural-language text, source category or later LLM participates. The runner supplies BACKEND_BASE_URL, ACCEPTANCE_PLAN_PATH and output coordinates; it advertises BACKEND_API_ONLY. Every selected result requires HTTP evidence; PASS additionally requires the declared read-back/authorization/negative/side-effect strength. The adapter owns executable observation, not permission to relax the requirement.

Even a corrected `[BROWSER, PERSISTENCE]` or `[BROWSER, AUTHORIZATION]` obligation is selected by Stage 3. This is why producer and consumer must be corrected coherently, not by deleting BACKEND_API from A2 alone. [E12](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/backend_acceptance/backend_acceptance.py:70)

### Stage 4

Selection is REQUIRED plus explicit BROWSER membership. There is no post-freeze NLP classifier. The manifest must cover exactly selected IDs and require a real browser plus screenshot/network/console collection.

PASS requires real browser launch, page navigation, actions, screenshots, network and console evidence. Persistence/authorization/negative markers require corresponding supplemental proof. API calls may support fixture setup/read-back but cannot replace browser actions and DOM observations. Source/plan snapshots are checked; the shared real revalidator additionally verifies the freeze identity and protected adapter package. [E13](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/browser_acceptance/browser_acceptance.py:126) [E15](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/acceptance_revalidation.py:37)

### Stage 5 And Duplicated Scope

There is **no plan argument, VISUAL obligation selector, coveredObligationIds check or per-obligation visual accounting** in `run_visual_qa`. It evaluates supplied `pages[]` with independent `visualRules`. The shared revalidator always invokes it after Stage 4, independently of frozen VISUAL membership.

Actual geometry capabilities include blank/crashed page detection, document overflow, hidden/disabled/near-zero controls, clipping, missing labels, extreme truncation and critical overlap. Network/console findings concern broken rendered pages, not proof of business authorization.

`responsiveRequired` is optional and defaults false. It changes catastrophic-mobile severity only. Other noncritical overflow can remain IMPORTANT/nonblocking. Thus generic Stage-5 PASS alone does not prove ACC-020's strict no-overflow and complete UI-state requirements. The standalone evaluator can PASS no pages; the shared revalidator guards that with nonempty pages and existing screenshot files, but still does not check all frozen visual obligations/viewports.

**Duplicate state verdict scope:** YES for independently represented visual applicability/strength and adapter-selected scope that can diverge from frozen requirements. NO for actual competing backendRequired booleans. Coverage-matrix evidence is a derived frozen copy, and API/browser manifest declarations are constrained by selectors. A2's copies match; duplicate drift is not its first blocker. Visual rules and adapter scope are protected once the real context initializes, but that later protection does not prove their derivation from Stage 1. The read-only synthetic mobile evidence changes from PASS to FAIL when only responsiveRequired changes, with no Acceptance Plan involved. [E14](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/visual_qa/visual_qa.py:118) [E15](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/acceptance_revalidation.py:37) [E24](/Users/liuchenghan/Developer/canonical-workflow-blackbox-customers/java-spring-boot-stable-track-benchmark-a2-20260905T031546Z/acceptance-adapters/visual-rules.json:2)

## Adapter Evidence

### API Refusal

The frozen A2 adapter-generation prompt requires all selected IDs to be accounted for and explicitly forbids unrelated HTTP responses as browser/visual proof. Its instructions request BLOCKED when the runner cannot supply truthful evidence. [E19](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/java-spring-boot-stable-track-benchmark-a2-20260905T031546Z/adapter-generation/prompt.md)

- `api.cjs:14`: ACC-002 performs API logout/session-denial checks, then explicitly refuses proof of browser Logout/refresh.
- `api.cjs:30`: ACC-018 performs real business reads, then refuses to label those reads proof of navigation, role controls or destinations.
- `api.cjs:32`: ACC-020 performs real business reads, then refuses screenshot, responsive geometry, labels, retained input and UI loading/empty/error claims.

These are preserved **executable branches and declared contract blockers**, not live emitted test outcomes. The adapter was correct to fail closed at this observation boundary. Modifying it to report PASS would undermine independent acceptance. [E20](/Users/liuchenghan/Developer/canonical-workflow-blackbox-customers/java-spring-boot-stable-track-benchmark-a2-20260905T031546Z/acceptance-adapters/api.cjs:14) [E25](/Users/liuchenghan/Developer/canonical-workflow-blackbox-customers/java-spring-boot-stable-track-benchmark-a2-20260905T031546Z/acceptance-adapters/adapter-generation-result.json) [E28](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/java-spring-boot-stable-track-benchmark-a2-20260905T031546Z/first-blocker.json)

### Browser Coverage

`browser.cjs` implements ACC-020 through `presentation()`; `layoutAssertion()` uses actual document width, element visibility, clipping ratios and control overlap. The helper collects real response/requestfailed events, console/page errors, screenshots and DOM rectangles. Chromium contexts are created at all three required dimensions.

The code checks clean-state empty catalogs/lists, role views, validation messages and retained input, real delayed loading, deliberate transport failure/retry and empty search results. ACC-002 has real Logout/refresh/protected-navigation checks. ACC-018 checks exact role destinations and permitted/forbidden workflow controls.

Coverage is PARTIAL for current end-to-end operability: ACC-020's error-state test deliberately records a real aborted request, then emits FRAMEWORK/BLOCKED because Stage-4 validation treats every requestfailed event as critical. This is a separately documented downstream evidence-reporting limitation, not the first Stage-1 routing divergence, and no fix or separate next task is proposed here. Generated checks remain unexecuted; source inspection is not live functional proof. [E21](/Users/liuchenghan/Developer/canonical-workflow-blackbox-customers/java-spring-boot-stable-track-benchmark-a2-20260905T031546Z/acceptance-adapters/browser.cjs:25) [E22](/Users/liuchenghan/Developer/canonical-workflow-blackbox-customers/java-spring-boot-stable-track-benchmark-a2-20260905T031546Z/acceptance-adapters/browser-support.cjs:3) [E13](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/browser_acceptance/browser_acceptance.py:126)

### Visual Coverage

The visual collector creates real role contexts, captures representative catalog/list/form/detail/login views at all three widths, scrolls for measurements and records screenshots/network/console. It also asserts validation feedback and input retention in a form. Generic QA evaluates the geometry records.

It does not enumerate all ACC-020 loading/empty/error workflows and does not report per-obligation visual PASS. Its incidental UI assertions do not transform Visual QA into the required independent browser acceptance stage. No screenshots or live visual results were produced in A2 or this diagnosis. [E23](/Users/liuchenghan/Developer/canonical-workflow-blackbox-customers/java-spring-boot-stable-track-benchmark-a2-20260905T031546Z/acceptance-adapters/visual.cjs:13) [E38](/Users/liuchenghan/Developer/canonical-workflow-blackbox-customers/java-spring-boot-stable-track-benchmark-a2-20260905T031546Z/acceptance-adapters/visual.json)

## Atomicity And Aggregation Decision

**Choose ATOMIC_SPLIT for independently meaningful cross-layer facts.** The existing model already permits multiple obligation IDs per source requirement, and results/findings attach to obligation and source IDs.

For the generic approval example:
```text
Source requirement
  -> atomic backend outcome:
       unauthorized approval is rejected; protected state remains unchanged
       evidence: BACKEND_API (+ authorization/negative/read-back strength)
  -> atomic browser outcome:
       unauthorized role does not see the approval control
       evidence: BROWSER (+ authorization/negative strength as justified)
```

Do not add backend proof to the UI atom merely because its subject concerns authorization. Do not infer that hiding a button proves the endpoint rejects unauthorized requests.

For ACC-020, preserve geometry constraints, each required UI-state behavior and retained-input/feedback outcome as independently accountable atoms or coherent same-observation cases. No business fact may disappear during splitting. Visual atoms may use the explicit browser/visual observation path supported by the corrected contract; browser workflow atoms still require functional browser acceptance.

Current multi-modal storage exists, but every selected Stage-3/4 runner receives the same whole action/expectedResult. Each stage aggregates all its required IDs. `RealAcceptanceRevalidator` and delivery require all mandatory stage statuses PASS. This is **global AND**, not ANY. There is no complete per-atom multi-modal ALL reducer with modality-specific expected results, especially no required-VISUAL coverage join. Atomic splitting fits current canonical findings, repair evidence and convergence tracking with less new machinery than a general multi-modal orchestration model. [E04](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/java-spring-boot-stable-track-benchmark-a2-20260905T031546Z/stage1/requirement-coverage-matrix.json) [E12](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/backend_acceptance/backend_acceptance.py:70) [E13](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/browser_acceptance/browser_acceptance.py:126) [E15](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/acceptance_revalidation.py:37) [E17](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/acceptance_findings.py:6) [E18](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/delivery/portable_delivery.py:131)

## Root Cause And Correction

**Primary:** C, `BACKEND_EVIDENCE_DEFAULT_FALLBACK_TOO_BROAD`.

**Earliest incorrect routing metadata:** `compiler.py:174`, called at line 224. ACC-020 is assigned API evidence with no backend-observable outcome. The splitter at 167/207 has already failed to separate its independently testable facts; that structural defect is earlier, but even a perfectly atomic layout requirement would still receive the universal backend default.

Secondary causes:

- A: deterministic Stage-1 modality misclassification, including persistence from presentation-state wording.
- B: incomplete atomic splitting and generic rather than concrete expected-result text.
- D: Stage 3 conflates proof-strength markers with backend modality.
- Missing pre-freeze observable-boundary consistency validation.
- Independent Stage-5 scope/rules and missing required-visual accounting, a later completeness/drift risk rather than A2's triggering error.

Not supported as the primary cause: post-freeze NLP routing, drift between A2's frozen plan and matrix, adapter refusal, customer domain/Java code, or provider/model choice.

### One Bounded Fix Contract

1. Keep the frozen Acceptance Plan as the only source of obligation routing. Retain the existing evidence vocabulary where possible, distinguishing observation modalities from proof-strength constraints. Any convenience flags, coverage copies and adapter ID lists must be derived, not separately editable truth.
2. Before freeze, split independently observable outcomes with provenance and concrete expected results. For unresolved semantics or uncertain splitting, use existing NEEDS_REQUIREMENT_CLARIFICATION/FAIL and unaccounted checks. Do not fabricate an action or default to another stage.
3. Remove universal BACKEND_API assignment. Backend-only, browser-only and visual observations require positive, supportable modality assignment. Add a bounded consistency guard using the compiler's resolved observation kind and expected outcome; unresolved interpretations fail closed. This is not a new UI/API/business DSL or large semantic engine.
4. Stage 3 selects explicit BACKEND_API, Stage 4 explicit BROWSER, and required Stage-5 visual scope/accounting derives from explicit VISUAL obligations. Persistence, authorization, negative and side-effect proof constrain already selected observations rather than independently routing to backend.
5. Preserve every source behavior and strict threshold. Required visual-atom coverage must not be replaced by a permissive global quality PASS. Existing additive baseline visual quality checks can remain. Browser functional acceptance stays independent.
6. Reuse this same contract through the existing real initial-validation/Stage-6 path, preserving canonical findings, IDs, freeze protection and all-required-PASS semantics. No Stage-7 routing change is shown necessary.

No domain words, requirement IDs, route names, responsive/mobile keyword exceptions, adapter exception, Stage-3 exclusion list, prompt optimization or model change is proposed.

### Initial Validation, Repair And Delivery

`RealAcceptanceRevalidator` loads the same plan, matrix, freeze and adapters, validates freeze identity, protects context/adapter files, invokes native Stage 3 then isolated Stage 4 then Stage 5, and aggregates canonical findings. Stage 6 constructs this same class by default. They therefore **share the same current contract, including its defects**. This is code-path evidence, not A2 execution proof.

The Stage-3/4 direct runners snapshot their supplied freeze inputs; they do not themselves perform the shared constructor's canonical freeze-identity validation. The full path does. Future routing should not introduce a repair-only map. Stage 7 already gates on all supplied stage statuses PASS; correcting upstream obligation coverage does not require a second delivery routing authority. [E15](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/acceptance_revalidation.py:37) [E16](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/repair/bounded_repair.py:358) [E17](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/acceptance_findings.py:6) [E18](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/delivery/portable_delivery.py:131)

## Read-Only Verification

No regression files were added or changed, and no live suite was run. Bounded in-memory production-function probes were used, with Python bytecode writes disabled:

| Probe | Observed current behavior |
| --- | --- |
| Recompile exact A2 requirements in memory | Plan and matrix identical to frozen artifacts |
| Freeze and coverage mirror comparison | Canonical hashes match; derived matrix matches |
| API/browser manifest ID sets | Exactly match 20/19 selected obligations |
| Pure synthetic HTTP rejection | Backend plus appropriate strength markers |
| Pure synthetic persistence | BACKEND_API + PERSISTENCE |
| Browser navigation/control visibility | Incorrectly gains BACKEND_API |
| Geometry phrased without responsive/mobile keyword | Incorrectly gains BACKEND_API |
| Approval rejection plus hidden control | One compound obligation, not atomized |
| Actionable unknown: System must frobnicate the quux | BACKEND_API and quality PASS |
| Exact example: Pages remain usable at mobile width without clipped controls | NEEDS_REQUIREMENT_CLARIFICATION, because no recognized action marker; not silently compiled |
| Responsive layout with loading states | BACKEND_API + BROWSER + PERSISTENCE + VISUAL |
| BROWSER + PERSISTENCE/AUTHORIZATION/NEGATIVE_BEHAVIOR | Stage 3 selects despite no BACKEND_API |
| BROWSER + VISUAL without strengths | Stage 3 excludes; Stage 4 selects |
| BROWSER plus sideEffects alone | Stage 3 selects |
| Geometry paired with API-only evidence | Quality gate incorrectly PASS |
| HTTP rejection paired with VISUAL-only evidence | Quality gate incorrectly PASS |
| Same synthetic catastrophic-mobile evidence, responsiveRequired false/true | Stage-5 evaluator PASS/FAIL without any plan input |

The probes expose defects, not passing acceptance. Full inputs/results are embedded in the companion machine diagnosis.

Existing Stage-1 tests assert browser/visual token presence, not absence of spurious API assignment. Stage-3's manually authored UI fixture is BROWSER+VISUAL without the conflicting strength markers. Stage-4 tests already use browser-plus-strength evidence; repair fixtures hand-author clean API/UI examples. These isolated tests miss compiler-to-selector composition. [E29](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/tests/test_acceptance_plan_stage1.py:70) [E30](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/backend_acceptance/tests/test_backend_acceptance.py:101) [E31](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/browser_acceptance/tests/test_browser_acceptance.py:68) [E32](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/repair/tests/revalidation_fixture.py:48)

### Future Deterministic Regressions

1. Pure API authorization -> BACKEND_API only (appropriate strength markers allowed), regardless of user/staff actor words.
2. Persistence/state transition -> BACKEND_API plus read-back strength.
3. Browser navigation/control visibility -> BROWSER, no backend selection from authorization strength.
4. Synthetic viewport/clipping requirement -> explicit VISUAL and/or BROWSER observation path as defined by the corrected contract; no API catch-all.
5. Cross-layer approval rejection and hidden control -> distinct atoms with separate expected outcomes and complete original source coverage.
6. Stage 3 excludes BROWSER-only obligations even with PERSISTENCE/AUTHORIZATION/NEGATIVE_BEHAVIOR or side-effect metadata; invalid contradictory input fails closed.
7. Stage 4 cannot PASS a browser obligation using only API evidence; missing DOM/actions/screenshots stays blocked/failed.
8. Stage 5 cannot satisfy HTTP/business semantics and must account for every required visual atom/page/viewport; generic quality PASS is not missing coverage proof.
9. Unknown actionable semantics fail NEEDS_REQUIREMENT_CLARIFICATION or FAIL; never default backend/browser/visual.
10. Initial validation and real Stage-6 revalidation call identical selector/accounting implementation with frozen adapters and oracle hashes.
11. Coverage mirrors/manifest IDs/visual applicability are deterministic derivatives; contradictory scope or missing evidence fails before PASS.
12. Global acceptance remains all required obligations/stages PASS, with canonical finding identity and unchanged repair accounting.

Use synthetic cross-domain wording and paraphrases, not ceramics IDs/text fixtures. A live Codex smoke is unnecessary for a purely deterministic contract fix; integration proof later needs a fresh Stage-1 Java lineage, for example A3, after the fix is proven. A2 must not be edited or resumed.

## Preservation

Baseline and verification hashes match for all three scoped trees:

| Scope | Regular files | SHA-256 tree hash |
| --- | --- | --- |
| Active repository excluding runs/outputs/dependencies/builds | 671 | `f00b788aff728331f7a4f119dfd2176a3fe723d9097c1dfc97252426a7348333` |
| A2 run | 37 | `f6729ad777454034fccb1bae805b17c788fa2659d1872c39503f6e27f3cda43b` |
| A2 customer parent including adapters | 25004 | `7b9ef3cc4831dd9a107f890d50cd41fa8b744a6f035d4dc41445e8f8b9def428` |

Snapshots exclude `.git`, `node_modules`, `target`, `dist`, `build`, `__pycache__`, `.venv`, `.DS_Store` and symlink files. The repository snapshot additionally excludes `runs` and these two requested outputs; the A2 run is independently hashed. This verifies scoped source/input/adapter/historical output preservation, not ignored build/dependency contents. Pre-existing dirty tracked and untracked work was left untouched. `git diff --check` passed.

Only the requested report and machine diagnosis were created. No framework, customer, acceptance, adapter or historical A2 edits occurred.

## Required Final Lines

Scope notes for the following concise flags: singular proof flags concern the **whole ACC-020**; browser YES denotes capability, not a current live PASS; visual NO denotes inability to prove its full composite semantics. Stage-1 routing is hash-frozen YES, while complete Stage-3/4/5 routing authority is not unified. Duplicate-state/drift YES refers to independent visual scope/rules after Stage-1 freeze and before real-context protection, **not** observed A2 plan mutation or a duplicated backend flag. Unknown-to-backend YES concerns requirements that pass the action/ambiguity heuristics. Browser/visual observability YES describes their intended observation boundaries, not comprehensive semantic policing; browser API read-back is supporting evidence, not a substitute.

```text
Conflicting Obligation ID(s) = ACC-020 (primary); ACC-002, ACC-018 (related)
Source Requirement ID(s) = REQ-020 (primary); REQ-002, REQ-018 (related)
Frozen Evidence Requirement(s) = ACC-020=[BACKEND_API,BROWSER,PERSISTENCE,VISUAL]; ACC-002=[BACKEND_API,BROWSER]; ACC-018=[BACKEND_API,BROWSER,PERSISTENCE,AUTHORIZATION]
Stage 3 Selected Obligation = YES
Backend Evidence Can Truthfully Prove Obligation = NO
Browser Evidence Can Truthfully Prove Obligation = YES
Visual Evidence Can Truthfully Prove Obligation = NO
Evidence Routing Authority = PARTIAL: frozen plan evidenceRequirements/criticality/sideEffects for Stage 3/4; independent adapter scope and visualRules for Stage 5
Stage 1 Routing Frozen = YES
Stage 3 Reclassifies Frozen Obligation Text = NO
Stage 4 Reclassifies Frozen Obligation Text = NO
Stage 5 Reclassifies Frozen Obligation Text = NO
Duplicate Independently Mutable Routing State = YES
Backend Fallback Present = YES
Unknown/Unclassified Obligation Defaults To Backend = YES
Frozen Evidence Contract Is Single Source Of Truth = NO
Stage Selection Flags Are Derived From Frozen Evidence = PARTIAL
Conflicting Obligation Is Atomic = NO
Composite Requirement Was Split Correctly = NO
Atomic Requirement Splitting Supported = PARTIAL
Multi-Modal Evidence Supported = PARTIAL
Recommended Representation For Composite Cross-Layer Behavior = ATOMIC_SPLIT
A2 API Adapter Defect = NO
API Adapter Correctly Refused Impossible Backend Proof = YES
Browser Adapter Can Cover Conflicting Behavior = PARTIAL
Visual QA Can Cover Conflicting Behavior = PARTIAL
Acceptance Adapters Should Reclassify Frozen Requirements = NO
First Contract Divergence = compiler.py:174 unconditionally inserts BACKEND_API before freeze; incomplete splitting at 167/207 precedes this
Primary Root Cause = BACKEND_EVIDENCE_DEFAULT_FALLBACK_TOO_BROAD
Secondary Root Cause(s) = STAGE1_EVIDENCE_MODALITY_MISCLASSIFICATION; COMPOSITE_REQUIREMENT_NOT_ATOMICALLY_SPLIT; STAGE3_SELECTION_IGNORES_FROZEN_EVIDENCE_SEMANTICS; missing semantic guard; unbound Stage-5 coverage
Generic Framework Defect = YES
Customer/Domain-Specific Defect = NO
Provider/Model Defect = NO
Backend/API Evidence Limited To Backend-Observable Behavior = NO
Browser Evidence Limited To Browser-Observable Behavior = YES
Visual Evidence Limited To Visual/Layout-Observable Behavior = YES
Evidence Modality Semantic Validation Exists = NO
Initial Validation Routing And Stage 6 Revalidation Routing Share Same Contract = YES
Routing Can Drift After Acceptance Freeze = YES
Duplicate Routing State Can Produce Contradictions = YES
Ceramics-Specific Rules Proposed = 0
Responsive Keyword Special Case Proposed = NO
Mobile Keyword Special Case Proposed = NO
API Adapter Exception Proposed = NO
Stage 3 Special-Case Exclusion Proposed = NO
New Business DSL Proposed = NO
New Stage-Specific Finding Model Proposed = NO
Framework Functional Changes During Diagnosis = 0
Customer Source Changes During Diagnosis = 0
Frozen Acceptance Changes During Diagnosis = 0
Acceptance Adapter Changes During Diagnosis = 0
Codex Agent Invocations During Diagnosis = 0
Benchmark Attempts During Diagnosis = 0
A2 Historical Evidence Mutated = NO
Evidence Routing Diagnosis Confidence = HIGH
```

## Evidence Index

- [E01](/Users/liuchenghan/Developer/canonical-business-template-blackbox/BLACK_BOX_AGENTIC_V1_GENERAL_CODEX_SWITCH_AND_JAVA_SPRING_BOOT_BENCHMARK_A2_REPORT.md) Historical first blocker, engineering results, and stages not reached.
- [E02](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/java-spring-boot-stable-track-benchmark-a2-20260905T031546Z/requirements/ceramics-studio-firing-queue-requirements.md:36) REQ-020; related REQ-002 line 6 and REQ-018 line 31.
- [E03](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/java-spring-boot-stable-track-benchmark-a2-20260905T031546Z/stage1/black-box-acceptance-plan-v1.json) acceptanceObligations ACC-002, ACC-018, ACC-020 and sourceRequirements.
- [E04](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/java-spring-boot-stable-track-benchmark-a2-20260905T031546Z/stage1/requirement-coverage-matrix.json) sourceToObligations and obligationToSources.
- [E05](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/java-spring-boot-stable-track-benchmark-a2-20260905T031546Z/stage1/acceptance-plan-freeze-manifest.json) Frozen canonical-object hashes and PASS.
- [E06](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/compiler.py:167) split_actions; evidence_for line 173/default line 174; compile line 192; expected result line 245.
- [E07](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/models.py:50) Actual AcceptanceObligation dataclass; evidenceRequirements list line 59.
- [E08](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/schemas/black-box-acceptance-plan-v1.schema.yaml:21) Documented controlled evidence values, not a second runtime classifier.
- [E09](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/quality.py:28) Structural quality gate; evidence checks line 49; no observation-semantic validation.
- [E10](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/traceability.py:4) Derived coverage copies, not stage-selection authority.
- [E11](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/freeze.py:22) Canonical plan/matrix hash freeze.
- [E12](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/backend_acceptance/backend_acceptance.py:70) Stage-3 selector, strength 81, manifest 116, executor 142, validator 227, aggregate 279, runner 324.
- [E13](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/browser_acceptance/browser_acceptance.py:126) Stage-4 selector, manifest 136, executor 223, fault check 258, validator 318, aggregate 386, runner 435.
- [E14](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/visual_qa/visual_qa.py:118) Page geometry evaluator, independent responsiveRequired at 170, aggregation 177, runner 206.
- [E15](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/acceptance_revalidation.py:37) Shared initial/repair implementation; protection 48-89; stages 156-192; AND aggregation 221.
- [E16](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/repair/bounded_repair.py:358) Default real revalidator reused by Stage 6.
- [E17](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/acceptance_findings.py:6) Canonical findings preserve obligation/source IDs for Stage 3/4; visual items only if collector supplies IDs.
- [E18](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/delivery/portable_delivery.py:131) Stage-status all-PASS gate; no independent obligation routing.
- [E19](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/java-spring-boot-stable-track-benchmark-a2-20260905T031546Z/adapter-generation/prompt.md) Frozen 20 backend/19 browser accounting and impossible-proof BLOCKED instruction.
- [E20](/Users/liuchenghan/Developer/canonical-workflow-blackbox-customers/java-spring-boot-stable-track-benchmark-a2-20260905T031546Z/acceptance-adapters/api.cjs:14) ACC-002 backend checks and explicit refusal; ACC-018 line 30; ACC-020 line 32.
- [E21](/Users/liuchenghan/Developer/canonical-workflow-blackbox-customers/java-spring-boot-stable-track-benchmark-a2-20260905T031546Z/acceptance-adapters/browser.cjs:25) Logout and refresh; ACC-018 line 41; ACC-020 presentation 44-54; launcher 56.
- [E22](/Users/liuchenghan/Developer/canonical-workflow-blackbox-customers/java-spring-boot-stable-track-benchmark-a2-20260905T031546Z/acceptance-adapters/browser-support.cjs:3) Three viewports; actual network/console collection; DOM geometry and screenshots lines 11-17.
- [E23](/Users/liuchenghan/Developer/canonical-workflow-blackbox-customers/java-spring-boot-stable-track-benchmark-a2-20260905T031546Z/acceptance-adapters/visual.cjs:13) Actual browser viewport/role/route collection and validation feedback; no frozen obligation-ID coverage.
- [E24](/Users/liuchenghan/Developer/canonical-workflow-blackbox-customers/java-spring-boot-stable-track-benchmark-a2-20260905T031546Z/acceptance-adapters/visual-rules.json:2) Independently provided responsiveRequired true.
- [E25](/Users/liuchenghan/Developer/canonical-workflow-blackbox-customers/java-spring-boot-stable-track-benchmark-a2-20260905T031546Z/acceptance-adapters/adapter-generation-result.json) Generated explicit blockers; acceptanceExecuted false; manifest validation; inspected contract hashes.
- [E26](/Users/liuchenghan/Developer/canonical-workflow-blackbox-customers/java-spring-boot-stable-track-benchmark-a2-20260905T031546Z/acceptance-adapters/obligation-map.json) Generated coverage document and explicit limitations; not production routing authority.
- [E27](/Users/liuchenghan/Developer/canonical-workflow-blackbox-customers/java-spring-boot-stable-track-benchmark-a2-20260905T031546Z/acceptance-adapters/context.json) Frozen paths, runtime coordinates, diversityRequired false; does not fix visual applicability to plan.
- [E28](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/java-spring-boot-stable-track-benchmark-a2-20260905T031546Z/first-blocker.json) Historical static contract-inspection blocker, not executed Stage-3 result.
- [E29](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/tests/test_acceptance_plan_stage1.py:70) Existing browser/visual test checks presence, not absence of spurious backend evidence.
- [E30](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/backend_acceptance/tests/test_backend_acceptance.py:101) UI fixture BROWSER,VISUAL avoids cross-strength selector collision.
- [E31](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/browser_acceptance/tests/test_browser_acceptance.py:68) Browser fixtures use PERSISTENCE/AUTHORIZATION/NEGATIVE_BEHAVIOR.
- [E32](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/repair/tests/revalidation_fixture.py:48) Hand-authored API/UI obligations do not exercise compiler modality assignment.
- [E33](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/generation/ui_brief.py:46) Derived visual/auth/browser locals and design text; no stage routing flags.
- [E34](/Users/liuchenghan/Developer/canonical-business-template-blackbox/BLACK_BOX_AGENTIC_V1_ACCEPTANCE_MODEL.md:3) Intended atomic-obligation/frozen-plan trust boundary; conceptual booleans not actual model.
- [E35](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/java-spring-boot-stable-track-benchmark-a2-20260905T031546Z/stage1/accounting.json) 20 source/20 obligations, 20 backend, 19 browser, 1 visual, no ambiguity.
- [E36](/Users/liuchenghan/Developer/canonical-workflow-blackbox-customers/java-spring-boot-stable-track-benchmark-a2-20260905T031546Z/acceptance-adapters/api.json) Declared backend coveredObligationIds exactly match selector.
- [E37](/Users/liuchenghan/Developer/canonical-workflow-blackbox-customers/java-spring-boot-stable-track-benchmark-a2-20260905T031546Z/acceptance-adapters/browser.json) Declared browser coveredObligationIds exactly match selector.
- [E38](/Users/liuchenghan/Developer/canonical-workflow-blackbox-customers/java-spring-boot-stable-track-benchmark-a2-20260905T031546Z/acceptance-adapters/visual.json) Command manifest, no coveredObligationIds.
- [E39](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/java-spring-boot-stable-track-benchmark-a2-20260905T031546Z/immutability-and-cleanup-result.json) Historical A2 preservation audit.

## One Next Action

`FIX_ACCEPTANCE_EVIDENCE_MODALITY_AND_STAGE_ROUTING_CONTRACT`

This is one bounded producer/consumer contract correction, not an A2 salvage, a broad Stage-1 rewrite or multiple independent compatibility patches. It was not implemented. Evidence routing is a trust boundary: a validator must never claim PASS for behavior its observations cannot establish.

STAGE 1→3 ACCEPTANCE EVIDENCE ROUTING CONTRACT DIAGNOSIS COMPLETE
