# Canonical Workflow V2 Architecture Design

Architecture Task = DESIGN_ONLY
V4 Benchmark Executed = NO
Current P1/P2/P3 Modified = NO
Current P4-P8 Modified = NO
Customer Functional Source Changes = 0
Recommended Architecture Pattern = SOFT_SEMANTIC_FRONTEND_HARD_VERIFIED_BACKEND
LLM Semantic Compression Is Intentional = YES
Strong Semantic Prompt Is Framework Asset = YES
Atomic Requirement Details Preserved = YES
Every Atomic Requirement Requires Independent Capability Mapping = NO
Capability-Level Traceability Preserved = YES
P4 Execution Integrity Preserved = YES
P5 Validation Preserved/Adapted = YES
P6 Real Browser QA Preserved = YES
P7 V1.16 Bounded Repair Philosophy Preserved = YES
P8 Delivery Authority Preserved = YES
Equipment-Rental-Specific Architecture Rules Added = 0
Pet-Clinic-Specific Architecture Rules Added = 0
Normal Generation Prompt Target = SHORT
New Module Extension Requires Central Parser Modification By Default = NO
New UI Module Extension Requires Central Parser Modification By Default = NO
Patch-Hell Stop Rule Defined = YES
Big-Bang Rewrite Recommended = NO

## Recommendation

Adopt a V2 semantic frontend:

RAW REQUIREMENTS
-> Semantic Blueprint Agent V1
-> deterministic Blueprint Validator
-> Template Catalog Composer
-> Blueprint to current P4 adapter
-> P4 Materializer
-> P5 Validation
-> P6 Browser QA
-> P7 bounded repair
-> P8 delivery.

This is Option B with an explicit catalog/composition adapter. It replaces atomic P2 mapping as the main semantic mechanism with a versioned Business Blueprint containing 10-40 meaningful capabilities, each carrying roles, entities, fields, workflows, pages, validation expectations, template hints, and source references. Atomic details stay inside capability specifications and trace evidence; they no longer each need independent capability mappings.

## Diagram

```text
RAW REQUIREMENTS
       |
       v
+------------------------------------------------+
| Semantic Blueprint Agent V1                    |
|                                                |
| - roles and permissions                        |
| - semantic capabilities                        |
| - entities, fields, relationships              |
| - workflows, states, transitions, effects      |
| - pages, navigation, UI composition            |
| - product language and policies                |
| - demo data and auth expectations              |
| - capability-level traceability evidence       |
+----------------------+-------------------------+
                       |
                       v
              Blueprint Validator
                       |
                       v
              Template Catalog Composer
                       |
                       v
              Blueprint -> P4 Adapter
                       |
                       v
                  P4 Materializer
                       |
============ HARD VERIFIED BACKEND ==============
                       |
                       v
                  P5 Validation
                       |
                       v
                  P6 Browser QA
                       |
                       v
                  P7 Repair V1.16
                       |
                       v
                  P8 Delivery
```

## Why V1 Worked, And Where It Bent Too Far

Prompt plus template originally worked well because the LLM performed semantic compression naturally. It could read a raw section like maintenance, understand fields, assignment, status, maintenance types, and CRUD as one business capability, and then apply rich templates and rule Markdown without forcing each noun into a separate mapping.

The formal P1/P2/P3 pipeline improved truthfulness. It introduced machine-readable phase artifacts, gates, failure classes, unmapped requirement evidence, role preservation, module selection, product planning, and a controlled handoff into P4. This made false success harder.

The over-engineering appeared when P1 atomized open-world business text into hundreds of REQUIRED rows and P2 became responsible for proving each one as an independent mapping. The equipment-rental V3 result, 319 required requirements and 59 still unmapped after bounded accounting, is useful evidence that the architecture is asking deterministic P2 to do open-world semantic interpretation.

319 atomic REQUIRED mappings are problematic because they scale with wording detail rather than business structure. They incentivize keyword patches, benchmark-specific mapping rules, and fake capabilities for cross-cutting constraints such as product language or demo policy.

## Traceability Redesign

Strict traceability moves to semantic capability level. The Blueprint must strictly trace every major raw section to one of these construct types: capability, entity, workflow, role, policy, navigation group, UI expectation, demo-data expectation, or cross-cutting constraint.

Specification-level traceability remains for atomic details. Every REQUIRED atomic item must appear in `includedAtomicDetails` under a semantic parent or in a cross-cutting construct. The validator checks preservation and dangling references, but P4/P5 reason over capability fulfillment plus detail coverage instead of requiring one mapping row per field.

Requirement Traceability Contract V1 should be repurposed, not removed. It becomes the compatibility trace contract that can express capability-level states and detail-level preservation evidence during migration. Old atomic trace rows remain available for A/B comparison and regression evidence.

## LLM Boundary

The LLM decides semantic grouping, capability identification, entity inference, relationship inference, workflow interpretation, template/module selection among catalog-compatible choices, UI composition intent, Chinese/English understanding, and semantic compression.

The LLM must output structured Blueprint V1 JSON/YAML only. It may not silently drop details, bypass validation, invent unavailable templates without marking extension needs, or emit generated customer code.

## Deterministic Boundary

Deterministic code owns schema validation, ID uniqueness, reference integrity, template catalog validity, required language preservation, major section coverage, atomic detail attachment checks, giant-capability and over-fragmentation guards, build verification, Docker provenance, runtime verification, browser QA, accessibility checks, bounded repair safety, transactional rollback, and delivery sanitization.

The hard boundary before P4 is: Blueprint schema valid, major raw sections accounted, required atomic details attached, no dangling references, template/module selections valid or explicitly marked as extension requests, product language and non-production constraints preserved.

## P1/P2/P3 Disposition

P1: REPURPOSE. Keep raw intake, normalization aids, language detection, and requirement section extraction. Stop treating P1 atomic rows as the central unit that must each become a P2 mapping.

P2: DEPRECATE AS PRIMARY FRONTEND after evidence. Its useful responsibility becomes compatibility mapping, module/catalog validation, and old-vs-new comparison. Atomic direct mapping should not remain the main semantic mechanism.

P3: MERGE into Blueprint plus composer over time. Product identity, UI DNA, navigation, demo data, role landings, and validation expectations fit naturally inside the Blueprint. During migration, P3 artifacts can still be generated by the adapter for current P4.

## Business Blueprint V1 Schema

Blueprint V1 is domain-neutral and versioned. It should support future domains such as property management, warehouse operations, education, event operations, B2B ordering, fitness, logistics, repair services, reservations, and internal admin tools without new top-level domain fields.

Conceptual schema:

```yaml
blueprintVersion: "1.0"
product:
  name: string
  description: string
  primaryLanguage: string
  productMode: DEMO | CUSTOMER_SOURCE | INTERNAL_TOOL
  demoPolicy: string
roles:
  - roleId: string
    name: string
    description: string
    capabilities: [capabilityId]
    authExpectation:
      loginRequired: boolean
      demoAccountRequired: boolean
capabilities:
  - capabilityId: string
    name: string
    type: CRUD | WORKFLOW | CONTENT | ANALYTICS | MEDIA | AUTH | CROSS_CUTTING | OTHER
    description: string
    required: boolean
    roles: [roleId]
    entities: [entityId]
    actions: [string]
    workflows: [workflowId]
    pages: [pageId]
    filters: [string]
    navigation: [navId]
    validationExpectations: [string]
    templateHints:
      templateFamilyId: string
      uiPatterns: [string]
      backendPatterns: [string]
    sourceRefs:
      sourceSections: [string]
      sourceRequirementRefs: [string]
      includedAtomicDetails:
        - detailId: string
          sourceText: string
          detailType: FIELD | ACTION | STATUS | RULE | UI | POLICY | DATA | OTHER
entities:
  - entityId: string
    name: string
    fields:
      - fieldId: string
        name: string
        typeHint: string
        required: boolean
    relationships:
      - targetEntityId: string
        relationType: string
    lifecycle:
      states: [string]
      initialState: string
      terminalStates: [string]
workflows:
  - workflowId: string
    name: string
    actors: [roleId]
    states: [string]
    transitions:
      - from: string
        action: string
        to: string
        actor: roleId
        guards: [string]
        effects: [string]
    relatedCapabilities: [capabilityId]
navigation:
  - role: roleId
    entries:
      - navId: string
        label: string
        targetPage: pageId
        routeExpectation: string
ui:
  layoutIntent: string
  pageHierarchy: [{pageId: string, name: string, purpose: string}]
  reusableUiModules: [string]
  dashboardExpectations: [string]
  responsiveRequirements: [string]
demoData:
  requiredDataScenarios: [string]
  roleAccountExpectations: [{roleId: string, required: boolean}]
crossCutting:
  productLanguage: string
  nonProductionConstraints: [string]
  securityDemoConstraints: [string]
  accessibilityExpectations: [string]
  globalRules: [string]
traceability:
  capabilitySourceRefs: [{capabilityId: string, sourceSections: [string]}]
  atomicSpecificationRefs: [{detailId: string, parentConstructId: string}]
  compressionEvidence: [{capabilityId: string, rationale: string}]
```

## Blueprint Validator

The validator must check schema correctness, unique capability IDs, role/entity/workflow/navigation references, valid workflow states, language preservation, major raw section accounting, required atomic detail attachment, absence of dangling references, valid template hints, and controlled failure categories.

It should not try to prove the LLM's whole business interpretation. It should distinguish `SEMANTIC_COVERAGE_GAP`, `INVALID_BLUEPRINT`, `UNKNOWN_TEMPLATE_SELECTION`, `DANGLING_REFERENCE`, `OVER_FRAGMENTED_BLUEPRINT`, `GIANT_CAPABILITY`, `CONTRADICTORY_WORKFLOW`, and `UNRESOLVED_REQUIREMENT`.

Validation retry is bounded: Semantic Agent output -> validator findings -> Semantic Agent correction, maximum two correction attempts. After that, stop with `MANUAL_REVIEW_REQUIRED` or an equivalent frontend-blocked state.

## Compression Guards

Coverage avoids both extremes. Every major REQUIRED section must be represented, every required atomic item must link to a semantic parent or cross-cutting construct, capability sizes must remain explainable, and no dropped details are allowed.

The giant-capability guard should combine evidence: unrelated source sections, unrelated entity domains, unrelated workflows, excessive navigation spread, and vague compression rationale. Numeric thresholds can warn, but failure should be based on incoherent grouping evidence, not count alone.

The over-fragmentation guard flags capabilities that are merely fields, statuses, labels, or single data attributes without independent lifecycle or user value. Fields should normally live under an entity and a meaningful capability.

## Template Catalog Interface

The LLM should discover reusable building blocks through a compact machine-readable catalog generated from repository templates and rule files. The current `requirement-workflow/knowledge/canonical-module-capabilities.yaml` is the seed shape.

Catalog entries should include `templateFamilyId`, `supportedCapabilityTypes`, `supportedPagePatterns`, `supportedEntityPatterns`, `supportedWorkflowPatterns`, `supportedUiModules`, `constraints`, `extensionPoints`, `dependencies`, `conflicts`, and `validationHooks`.

The catalog should use generic primitives such as `CRUD_ENTITY`, `TABLE_FILTER`, `DETAIL_PAGE`, `STATUS_WORKFLOW`, `DASHBOARD_METRIC`, `FILE_UPLOAD`, and `ROLE_NAVIGATION`. It should not require central parser edits for pet-clinic, equipment-rental, or future domain nouns.

Adding a new backend module should mean adding implementation, registering module metadata/catalog entry, optionally adding reusable rules, and validating hooks. Adding a UI module such as timeline, calendar, kanban, map, comparison panel, workflow stepper, or analytics family should mean adding the component/template and metadata, not editing a giant P2 switch.

Reusable module contract:

```yaml
moduleId: string
moduleType: BACKEND | FRONTEND | FULL_STACK | VALIDATION
capabilitiesProvided: [string]
requiredInputs: [string]
optionalInputs: [string]
generatedArtifacts: [string]
supportedEntities: [string]
supportedActions: [string]
supportedWorkflows: [string]
uiPatterns: [string]
dependencies: [moduleId]
conflicts: [moduleId]
validationHooks: [string]
```

Composition conflicts are handled through catalog metadata plus Blueprint references. A file-upload capability can depend on media, a status workflow can depend on entity CRUD, a dashboard can consume multiple capabilities, and a role restriction can constrain all generated pages without forcing domain-specific mapping rules. The validator checks conflicts/dependencies generically: referenced modules exist, dependencies are selected, conflicts are explained or rejected, and cross-capability effects point to valid entities/states.

Generic workflow model:

```yaml
workflowId: string
actors: [roleId]
relatedEntities: [entityId]
states: [string]
transitions:
  - from: string
    action: string
    to: string
    actor: roleId
    guards: [string]
    effects:
      - targetEntity: entityId
        effect: string
```

This supports approvals, returns, maintenance, bookings, orders, reviews, fulfillment, onboarding, and repair services without full BPMN complexity.

## P4 Integration

Current P4 can remain mostly intact. The first adapter translates Blueprint V1 into the existing P4 inputs: customer build spec, module selection, role capability matrix, domain extension plan, product plan, media/demo policy, and traceability summary. P4 execution integrity remains unchanged: source hash checks, safe output checks, runtime dialect gates, build gates, Docker service graph, media provider boundary, role materialization evidence, runtime policy evidence, and true materialization gates stay authoritative.

Eventually P4 should consume Blueprint plus template composition plan directly, but Stage 1 should not require that.

## P5/P6/P7/P8 Evolution

P5 becomes Blueprint-aware by validating capability vs implementation: expected entities, fields, routes, actions, statuses, workflows, authorization, persistence, seed data, and materialization manifest evidence. It should validate broad detail coverage statically without requiring one browser test per atom.

P6 derives high-value runtime contexts from the Blueprint: required roles, role landings, important routes, product language, critical controls, critical workflows, media/chart surfaces, and representative viewport cases. Runtime verification should be sampled by criticality, role coverage, workflow coverage, and UI pattern coverage.

P7 remains finding-based. It receives bounded P5/P6 findings and optional Blueprint context as diagnostic metadata. It must not become a general generator or use the entire Blueprint as permission to rewrite the product.

P8 remains delivery authority. It consumes current-run Blueprint/runtime/auth evidence, sanitized delivery manifest, working demo identities from the run, and customer smoke evidence. It must not rely on stale benchmark credentials.

Demo/auth ownership should be explicit: Blueprint owns role/account expectations, P4 owns credential materialization into the runtime, P5/P6 own runtime auth evidence, P7 may repair only handed-off customer-code auth defects, and P8 owns delivery smoke identity. Product language remains `crossCutting.productLanguage` and drives UI text, demo data, validation expectations, and browser QA; it must not become a fake capability mapping.

## Architecture Options

| Option | Summary | Score |
| --- | --- | --- |
| A | P1 Semantic Compiler -> P2 Blueprint Composer -> P3 Blueprint Validator -> P4 | Good migration naming, but preserves too much phase coupling. |
| B | Single Semantic Blueprint Agent -> deterministic Blueprint Validator -> P4 adapter | Best semantic flexibility, lowest parser coupling, cleanest user model, moderate migration risk. |
| C | P1 Requirement Interpreter -> P2 Capability Composer -> P3 Materialization Planner -> P4 | Debuggable, but still invites the old P1/P2/P3 split to recreate atomic gates. |
| Recommended | Semantic Blueprint Agent + Validator + Catalog Composer + P4 Adapter | Chosen because it changes the semantic frontend while preserving the proven hard backend. |

Evaluation: Option B scores highest on semantic flexibility, cross-domain scalability, LLM leverage, template reuse, and reduced coupling. It is slightly harder to implement than small P2 patches, but much less risky than a big-bang rewrite because compatibility mode keeps old P1/P2/P3 available.

| Criterion | Option A | Option B | Option C |
| --- | --- | --- | --- |
| Semantic flexibility | MEDIUM | HIGH | MEDIUM |
| Cross-domain scalability | MEDIUM | HIGH | MEDIUM |
| Traceability | HIGH | HIGH | HIGH |
| Implementation complexity | MEDIUM | MEDIUM | HIGH |
| Coupling | MEDIUM | LOW | MEDIUM |
| LLM leverage | MEDIUM | HIGH | MEDIUM |
| Deterministic safety | HIGH | HIGH | HIGH |
| Template reuse | MEDIUM | HIGH | HIGH |
| Debuggability | HIGH | HIGH | HIGH |
| Migration risk | MEDIUM | MEDIUM | HIGH |

Bounded equipment-rental illustration only:

```yaml
capabilityId: CAP-MAINTENANCE
name: 维修与保养
type: WORKFLOW
entities: [MaintenanceRecord, Equipment]
fields:
  - 负责人
  - 开始日期
  - 完成日期
  - 状态
statuses:
  - 待处理
  - 处理中
  - 已完成
actions:
  - 创建维修记录
  - 更新维修记录
  - 完成维修
effects:
  - active maintenance sets equipment unavailable or under maintenance
  - completed maintenance may return equipment to available status
sourceRefs:
  sourceSections: [维修保养模块]
  includedAtomicDetails: [负责人, 状态, 开始日期, 完成日期, 故障维修, 定期保养]
```

The schema does not know maintenance specifically; this is one possible semantic capability produced from raw requirements.

## Migration Plan

Stage 0: freeze current working state and add architecture docs/schema proposals only. This task.

Stage 1: implement `IMPLEMENT_SEMANTIC_BLUEPRINT_V1_IN_PARALLEL_COMPATIBILITY_MODE`: add `requirement-workflow/semantic-blueprint/`, schema, prompts, Blueprint Agent, Blueprint Validator, and generated template catalog. Do not remove legacy frontend.

Stage 2: add Blueprint -> existing P4 compatibility adapter and run isolated materialization experiments.

Stage 3: make P5/P6 consume Blueprint expectations while retaining legacy traceability.

Stage 4: after A/B evidence, deprecate the atomic P2 direct-mapping requirement while preserving detail trace inside Blueprint specifications.

Stage 5: simplify normal invocation toward `generate-system requirements.md` or a short Codex prompt.

Rollback path: keep legacy P1/P2/P3 as the default frontend until Blueprint V1 beats or matches it on controlled benchmarks. If Blueprint underperforms, discard the adapter output and use existing P1/P2/P3 without historical artifact migration.

## A/B Benchmark Plan

Compare old P1->P2->P3 and new Semantic Blueprint on the same raw requirements. Measure capability coverage, atomic detail preservation, customer quality, Chinese UI quality, build success, P5 findings, P6 findings, repair rounds, delivery success, normal prompt length, framework-specific patches, domain-specific rules, and domain-specific framework changes required per new system.

Pet-clinic remains golden regression evidence. Equipment-rental becomes cross-domain stress evidence, not a target to patch until it passes. A future third Chinese benchmark should be unlike both, such as education operations or warehouse operations.

Objective evidence to deprecate old atomic mapping: Blueprint pipeline preserves all required details, reduces domain-specific parser changes to near zero, lowers or matches P5/P6/P7 findings, succeeds through P8 on at least pet-clinic plus two unrelated Chinese domains, and requires fewer benchmark-specific hardenings.

## Patch-Hell Stop Rule

Accept future hardening only when it fixes a generic abstraction, applies to multiple requirements, is domain-neutral, and reduces future special-case work. Reject one-benchmark keyword rules, one-domain noun mappings, validation exceptions to get PASS, speculative P7 repair strategies without cross-domain proof, and hundreds of atomic direct mappings.

Track red flags: benchmark-specific mapping rules added, domain-specific parser rules added, special-case repair strategies added, domain-specific framework changes per system, and normal prompt length. The most important scalability metric is `Domain-Specific Framework Changes Required Per New System`, with target value 0 or near 0.

## Coupling Assessment

| Coupling Type | Current | Proposed | Expected Change |
| --- | --- | --- | --- |
| Template coupling | MEDIUM | LOW | Catalog metadata replaces hidden prompt/template assumptions. |
| Rule coupling | HIGH | MEDIUM | Rule MDs become constraints and composition guidance, not business parsers. |
| Phase coupling | HIGH | MEDIUM | P4-P8 remain stable while frontend changes behind adapter. |
| Domain coupling | HIGH | LOW | LLM handles open-world domain interpretation. |
| Validation coupling | MEDIUM | MEDIUM | Deterministic checks remain, but move to Blueprint schema and capability evidence. |

## Answers To Required Questions

1. Prompt + Template worked because LLM semantic compression understood business modules from raw language.
2. P1/P2/P3 improved truthfulness, structured evidence, gating, and repair routing.
3. It became over-engineered when atomic rows became the unit of semantic mapping.
4. 319 required mappings create patch pressure and special-case incentives.
5. Capabilities, roles, workflows, entities, policies, and atomic details should remain traceable.
6. Strict traceability is capability-level; detail traceability is specification-level.
7. The LLM decides semantic grouping, open-world interpretation, relationships, workflows, and compatible template choices.
8. Deterministic logic validates schema, references, coverage, templates, builds, runtime, browser evidence, repairs, and delivery.
9. P1 is repurposed for raw intake and section extraction.
10. P2 is deprecated as the primary semantic mapper after A/B evidence.
11. P3 is merged into Blueprint/composer over time, with adapter output during migration.
12. Traceability Contract V1 is repurposed for capability/detail trace and compatibility evidence.
13. Blueprint uses templates through catalog hints and composer-selected template families.
14. Rule MD files become constraints and quality/composition guidance.
15. P4 consumes adapter-generated current P4 artifacts first, then Blueprint directly later.
16. P5 validates Blueprint capabilities against source/runtime materialization evidence.
17. P6 derives representative routes, roles, workflows, language, controls, and viewport expectations.
18. P7 stays bounded because generation belongs before P4; P7 repairs proven findings only.
19. P8 remains generic by consuming current-run evidence and delivery manifest, not benchmark defaults.
20. Coupling drops because business interpretation moves out of central deterministic mapping switches.
21. Patch hell is avoided by rejecting one-domain keyword/mapping hardenings.
22. New modules are registered with metadata, inputs, outputs, dependencies, conflicts, and validation hooks.
23. New UI modules are registered with UI pattern metadata and component/template contracts.
24. Future domains are handled by LLM semantic grouping plus generic module/catalog primitives.
25. The smallest migration step is `IMPLEMENT_SEMANTIC_BLUEPRINT_V1_IN_PARALLEL_COMPATIBILITY_MODE`.
26. Existing P4, P5, P6, P7, P8 tests can mostly be reused unchanged through adapter compatibility.
27. New tests are needed for Blueprint schema validation, detail preservation, giant capability guard, over-fragmentation guard, catalog selection, adapter output, and A/B metrics.
28. Rollback is to keep legacy P1/P2/P3 as default and discard Blueprint adapter output until evidence improves.
29. Old and new frontends are compared fairly by using the same raw requirements, same P4 backend where practical, same P5/P6/P7/P8 gates, and the same metrics.
30. Deprecating the old atomic path requires evidence that Blueprint preserves required details, succeeds through P8 across unrelated domains, reduces P5/P6/P7 findings, and keeps domain-specific framework changes near zero.

## Hard Gate Answers

Atomic P2 mapping is replaced by semantic Blueprint capabilities. Raw details are preserved in `includedAtomicDetails` and traceability refs under semantic parents. The LLM knows available templates through a generated compact catalog. New modules and UI modules are registered through metadata, not central parser edits. Blueprint validation prevents semantic loss through section/detail coverage, prevents one giant capability through coherence checks, prevents over-fragmentation by rejecting field-only capabilities, keeps strict capability traceability, and keeps specification-level atomic detail traceability.

Current P4 consumes the model through a compatibility adapter; most of P4 remains unchanged. P5 proves capability implementation through source/runtime evidence against expected entities, fields, routes, actions, statuses, and workflows. P6 derives high-value browser contexts from roles, routes, workflows, language, and UI patterns. P7 is not a generator because it only repairs bounded P5/P6 findings. P8 gets current-run identities from Blueprint demo/auth expectations plus P4 role materialization evidence. Chinese requirements are preserved naturally because semantic interpretation is an LLM responsibility and product language is a cross-cutting property. Unseen domains are supported through open-world Blueprint constructs and reusable catalog primitives. The 59-unmapped chase stops because details no longer need independent capability mappings.

Eventually obsolete: atomic P2 as primary semantic gate and standalone P3 product planning as a separate conceptual phase. Still useful: P1 raw intake helpers, trace contracts, module inventory, P4 materializer, P5/P6 evidence, P7 V1.16, P8 delivery policy, rule MD constraints, and existing tests.

## Cost, Reproducibility, And Debugging

Expected LLM calls: one Blueprint generation plus up to two bounded correction retries. Token cost increases in the semantic frontend because it sees raw requirements plus catalog and schema, but decreases benchmark prompt size because governance moves into versioned framework assets. Reproducibility comes from structured output, versioned prompts, schema validation, catalog snapshots, model/config metadata, and stored artifacts; exact byte-identical LLM output is not promised.

The Blueprint improves debugging because humans can inspect what the LLM understood, what modules it selected, what workflows it inferred, and what templates it intends to use before P4 writes code. Optional human override should exist at Blueprint level, while fully automatic mode remains available when gates pass.

## Scope And Reuse

Implementation scope estimate: LARGE, because it adds a new frontend, schema, validator, catalog builder, and adapter. Highest-risk areas are `requirement-workflow/compiler/`, `requirement-workflow/mapper/`, `requirement-workflow/planner/`, `requirement-workflow/executor/conversion_executor.py`, `requirement-workflow/tools/validate_workflow_artifacts.py`, and orchestration handoffs.

Reuse estimate: P4 MOST structurally intact through adapter; P5 SUBSTANTIAL; P6 MOST; P7 MOST; P8 MOST.

## Final Recommendation

Choose `SOFT_SEMANTIC_FRONTEND_HARD_VERIFIED_BACKEND`.

New semantic frontend components: `semantic-blueprint` schema, system prompt, repair prompt, template catalog builder, Semantic Blueprint Agent, Blueprint Validator, and Blueprint-to-P4 adapter.

P1 becomes raw intake/normalization support. P2 becomes legacy compatibility and A/B evidence. P3 becomes adapter-generated compatibility output and later folds into Blueprint/composer. Traceability Contract V1 becomes capability/detail trace and migration comparison evidence. P4-P8 execution integrity remains unchanged.

First implementation task: `IMPLEMENT_SEMANTIC_BLUEPRINT_V1_IN_PARALLEL_COMPATIBILITY_MODE`.

First A/B benchmark: pet-clinic golden plus equipment-rental V3 raw requirements, without V4 keyword patching.
