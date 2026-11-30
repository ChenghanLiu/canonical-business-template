# V1 Canonical Template Reuse And V2 Migration Audit

Task = AUDIT_V1_CANONICAL_TEMPLATE_REUSE_AND_DESIGN_V2_MIGRATION
Mode = READ_ONLY_ARCHAEOLOGY_AND_DESIGN
Repository = /Users/liuchenghan/Developer/canonical-business-template-blackbox
Git HEAD = 61ba1e70dbcee90dd9b10970f645a7dbd814f721
Hypothesis Verdict = PARTIALLY SUPPORTED
Recommended Option = B: template-preserving Builder adaptation, lightweight optional Finisher
Finisher Disposition = OPTIONAL ONLY
Implementation Performed = NO
Benchmark Executed = NO

## Findings First

The early canonical conversion branch **physically copied the full template and then adapted it**. Its retained pet-clinic source has 68 of the current root's 69 source paths, 60 byte-identical. Home, catalog, detail, Feedback, TaskWorkspace, dashboards, Login, Hero and both layouts are literally inherited. This is strong evidence for that branch's preservation mechanism.

However, **V1 was not one implementation**. Its later black-box branch creates an empty workspace and supplies a compiled generation prompt. Accepted A8 and unaccepted B14 use independently generated HTML/JavaScript/CSS, not the canonical Vue page tree. Consequently, attributing all V1 quality or success to canonical source inheritance would be incorrect.

**Current Factory V2 is not prompt-only or an empty frontend.** It already physically copies the shell, shared controls, CSS/tokens, identity pages, and twelve unchanged root page sources as read-only examples. Its Builder prompt already says to adapt complete pages. The missing step is making more of those complete compositions **runnable domain-neutral starting source**, rather than examples that require reconstruction and dependency removal.

Two concrete differences explain opportunities for visual degradation without proving aesthetic causality: V2 pares UI DNA down to palette plus compact/small/flat, omitting root header/composition activation; and its header supplies a simplified identity and a single flat navigation group. Its structural UI Floor does not require complete page composition, token values, or rendered hierarchy. The latest V3 Finisher run also stopped after a database OOM before AFTER browser validation. No new visual verdict is fabricated here.

## Evidence And Limits

All source identifiers below resolve through the [Evidence Index](/Users/liuchenghan/Developer/canonical-business-template-blackbox/architecture-audits/v1-template-reuse-v2-migration-20261001T055448Z/EVIDENCE_INDEX.md), which contains absolute paths and inspected line ranges. Bounded numbered excerpts and file SHA256 values are in [source-evidence.json](/Users/liuchenghan/Developer/canonical-business-template-blackbox/architecture-audits/v1-template-reuse-v2-migration-20261001T055448Z/source-evidence.json). Code, not a historical report's description, establishes each mechanism.

The comparison uses **current canonical source**, not a recovered historical Git revision. Exact matches therefore establish literal present-day identity; differences may reflect later root fixes as well as customer adaptation. Sequence ratios are source similarity measures, never visual scores. No customer application, browser, tests, build, Docker transition, or provider invocation was run. The human observation that the canonical UI is stronger is taken as the audit's motivation, not independently re-measured.

Three historical customer frontends were inspected: a real pet-clinic conversion snapshot, accepted A8, and generated but unaccepted B14. They represent different V1 architectures, not three aesthetically approved examples. Older service/lab/resort/grocery paths recorded in reports are absent from today's Desktop listing; those reports alone cannot establish source inheritance. Repeated pet-clinic delivery snapshots were not miscounted as different customers. No forbidden legacy canonical Desktop repository was inspected.

## Canonical Composition Inventory

The following taxonomy describes structures actually present, not a proposed configuration language. Seven page families share one cross-cutting shell. A Hero is a component within a composition, not an additional page family.

| Family | Actual complete source | Grammar that matters | Qualification |
| --- | --- | --- | --- |
| Product Entry | LoginView (C18) | Prominent identity, compact sign-in panel, demo accounts, loading/error feedback; optional split media surface | MINIMAL is a legitimate existing variant, not every login needs imagery |
| Product Landing | HomeView + HeroSection (C10/C19) | Image/copy hierarchy, primary action, ordered discovery/featured/category/content/announcement sections, band rhythm | Sections depend on runtime UI DNA and enabled content; not all sections should ship in every customer |
| Media Entity Browse | ResourcesView (C11) | Header, shared search/filter controls, category rail or media rows/grid, optional selected preview, pagination and states | Image identity is bound to records, not ornamental background media |
| Detail / Active Work | ResourceDetailView, TaskWorkspace, ReviewAdmin (C12/C14/C16) | Selected entity/task, metadata, state, contextual actions, attachments; gallery/transaction or queue/detail arrangements | ReviewAdmin has a styled .admin-split. TaskWorkspace uses .split-grid, for which no CSS rule was found: do not assume its intended two columns are implemented |
| Two-Pane Form / Records | FeedbackView (C13) | Left form, right status/reply/history list; stable heading, state branches and optional attachments | Concrete .split rule, 280-360px form rail + flexible history; no Hero is necessary |
| Operational Dashboard | DashboardView (C15) | Real aggregates, metric strip, chart grid, queues, role-specific personal/account sections | Executive, operational, personal and account variants exist; not a universal grid of identical cards |
| Management | AdminTableView, ReviewAdmin/MediaAdmin (C17/C16/F04) | Concise header, filters, scan-oriented rows, actions, pagination, edit dialog/drawer or queue/detail | MediaAdmin is a specialized composition, not proof that its media backend belongs in V2 |
| Shared Navigation Shell | PublicLayout/AdminLayout, AppHeader, MegaMenu (C07/C08/C09) | Sticky identity/header, hidden grouped navigation overlay, broad centered routed canvas, account actions, focus/ESC/outside-click behavior | Runtime dark tone comes from UI DNA activation, not simply the existence of a dark palette token |

The root's structural contract includes 1180px public content width, 1440px management width, centralized page padding and typography, shared section rhythm, meaningful card/media aspect ratios, form/record geometry and bounded state surfaces (C01-C05). A generous preset can raise public width to 1240px. Home uses .ui-dna-page with section spacing; Feedback uses the same shell/type/surface primitives without a Hero. Images cannot substitute for these relationships.

## 1. Actual V1 Generation Entrypoints

There are three executable V1-family routes and earlier manual adaptation guidance:

| Route | Entrypoint and actual path | Canonical frontend relationship |
| --- | --- | --- |
| Legacy P1-P4 conversion | run_canonical_workflow_v2.py -> workflow_orchestrator.py -> requirement_compiler.py -> canonical_mapper.py -> product_planner.py -> conversion_executor.py | Orchestrator passes its root as P4 --source; full source copy precedes adaptation (V01/V02/V10/V11) |
| Semantic Blueprint alternative | semantic_blueprint_agent.py -> adapt_blueprint_to_p4 -> emitted compatible build spec -> conversion_executor.py | Semantic intake/catalog selection changes; the P4 template-copy executor remains (V08/V09/V10/V11) |
| Later Black-Box Agentic V1 | blackbox/generation/executor.py -> prompt_compiler.py -> execute_stage2_generation / provider boundary | Fresh empty customer workspace plus compiled prompt; no canonical frontend copy step (B01-B04) |
| Original manual template adaptation | TEMPLATE_GUIDE / UI_CONVERSION_RULES | Describes preserve/adapt/extend; not an executable customer-generation receipt (D01/D02) |

The historical filename **Canonical Workflow V2** belongs to this V1-family evolution. It must not be confused with today's separate **factory-v2**. Product Finisher V1/V2/V3 are also Factory V2 experiments, not the P1-P8 pipeline.

## 2. Actual V1 Frontend Materialization Path

Legacy path: normalized requirements -> P2 business/module reuse and extension mapping -> P3 product/build specification -> build_plan -> COPY_TEMPLATE -> identity/locale/terminology/module/role configuration -> generated extension artifacts -> UI/navigation/media/demo configuration -> build/runtime verification. P4 gets the repository root explicitly, not a screenshot pack (V02/V10-V15).

Blueprint path: raw text -> Business Blueprint with roles/entities/workflows/pages/template hints -> catalog-backed compatibility adapter -> P4 build spec, role matrix, modules and extension semantics -> the same copy/materialize executor. The adapter currently supplies a fixed operational UI vocabulary rather than independently composing rich canonical Vue pages (V08/V09).

Later black-box path: requirements and frozen acceptance -> UI brief and compiled policies -> fresh workspace -> whole-app code generation. That path should not be used as evidence that P4 copied anything (B01-B04).

## 3. Was Canonical Frontend Physically Copied?

**YES for the P4 conversion paths. NO mandatory host copy in the later black-box path.** copy_template uses copytree/copy2 across the source; it excludes .git, node_modules, target, dist, .idea and .DS_Store, not business pages or orchestration directories (V11). Thus it copies far more than the frontend. The pet-clinic matches independently corroborate inheritance.

Do not transplant this full-root copy into V2: it also inherits old backend semantics, historical machinery and unrelated material.

## 4. Which Canonical Files Or Directories Were Reused?

P4 starts with the full frontend: package/toolchain, src/styles.css, App, layouts, config, locales, router, stores/api utilities, shared UI controls, dashboards and concrete views. Its core runtime pages keep calling inherited canonical endpoints. Media/seed/backend layers are inherited too unless adapted. Evidence is copy_template plus the observed 68 shared source paths, rather than a claim that every copied file is needed by the customer (V11; comparison).

## 5. Which Were Regenerated?

Identity metadata, locale/terminology/module policy, generated role-navigation/demo-account policy and additional Blueprint routes are written or transformed (V12/V15). New concepts produce frontend/src/customer/*List.vue, *Detail.vue, *Form.vue and *Selector.vue through frontend_code, alongside generated Java/SQL/tests (V13/V14).

These generated surfaces use generic table/dl/form/select markup and literal demo rows. They are not rich canonical page copies. BlueprintPageView is also a generic navigation/metric surface, not a mature workflow engine (V17). Therefore **new extension UI was not automatically equal in quality to preserved canonical pages**.

## 6. V1 AppShell Preservation

Copy-based conversion: **PRESERVED DIRECTLY**, with domain identity and role actions **ADAPTED**. The selected pet-clinic PublicLayout and AdminLayout are byte-identical to today's root. AppHeader differs modestly (line sequence ratio 0.9265), while MegaMenu is byte-identical. These are complete shell/interaction implementations, not an instruction to imitate them (C07-C09; comparison).

Later black-box: **REGENERATED**; A8/B14 use separate header/nav structures.

## 7. V1 Content Width And Layout Preservation

Copy branch: **PRESERVED DIRECTLY** through CSS and layout markup. Pet-clinic retains .canvas width:min(100%,var(--public-max-width)), auto centering, public/admin width variables, shared padding and layout grids. Its styles.css line ratio is 0.9346 against current root; the inspected differences chiefly include subsequent min-width/overflow hardening, not wholesale redesign (C01/C02/C05; comparison).

Later black-box: **REGENERATED**. A8/B14 each use their own max-width:1240px rules. A similar width alone does not prove copying.

## 8. V1 Typography And Tokens

Copy branch: **PRESERVED DIRECTLY**, with active preset values **ADAPTED when actually selected at runtime**. Shared page/section/card/body/caption typography and spacing/surface variables survive the copy. Pet-clinic's runtime uiDna.ts is byte-identical to root. P4's YAML write is not enough to prove a different runtime preset was applied (C01/C06/V14).

Later black-box: **REGENERATED**. Its CSS declares independent fonts/colors/layout rules.

## 9. V1 Page Composition Preservation

Core Home/Resources/ResourceDetail/Feedback/TaskWorkspace/Dashboard/AdminTable/Login: **PRESERVED DIRECTLY** in the pet snapshot, including whole templates and scripts. Identity, labels, role policy and data adapt around them. Generated concept pages: **REGENERATED**, structurally simpler. Runtime effect of arbitrary YAML page planning: **UNKNOWN unless explicitly wired** (C10-C18/V13-V17).

Copying a mature page gives a default hierarchy even when domain conversion is imperfect. It does not prove all original sections or capabilities are appropriate for the customer.

## 10. V1 Media Behavior

Media **placement/geometry is preserved**: Hero media slot, entity cover rows/cards, detail galleries, attached media and bounded placeholders (C10-C13/C19/C03-C05). **Assets/bindings are adapted or acquired**: P4 ACQUIRE_DEMO_MEDIA calls a media provider and writes provenance; inherited MediaAsset owner/slot workflows remain separate business infrastructure (V14).

Static acquisition/config presence does not prove a selected image renders in a customer. Existing media infrastructure is not the minimum visual mechanism to port wholesale. Real local media and honest placeholders remain useful, but no-image Feedback proves the grammar is broader than photography.

## 11. V1 Navigation Behavior

The shell/overlay/focus/group geometry is **PRESERVED DIRECTLY**. Customer links, visibility and landings are **ADAPTED** through generatedRolePolicy and route insertion (V15). Root AppHeader combines existing module groups with generated role entries; its MegaMenu applies permission/capability filtering (C08/C09).

CONFIGURE_NAVIGATION writes config/navigation.yaml; that operation alone does not rebuild AppHeader or its groups (V14). Retained demo groups or generic Blueprint destinations can still be wrong. Separate actual runtime role wiring from a planned menu list.

## 12. What V1 Domain-Converted

Brand/app titles, locale, terminology, enabled modules, role identities/permissions, post-login destinations, generated navigation, supporting entities, schema/model/API extensions, form/display fields, demo rows and media opportunities. The default mechanism is **surgical copy + targeted writes/additions**, not broad frontend regeneration (V10-V15).

However, inherited core API bindings and workflows remain unless transformed, and new generated components are not necessarily fully wired business experiences. Later black-box generation instead authors the app broadly. Neither branch justifies blindly retaining old laboratory terminology, routes or transactions.

## 13. UI_DNA Actual Role

It has four separate roles:

| Role | Actual consumer | Limit |
| --- | --- | --- |
| Descriptive design rules | UI_DNA/UI_SYSTEM/policy text loaded into Planner prompts | Guidance is not implementation |
| Machine-consumed planning vocabulary | Planner models emit preset/archetype/density/media fields; validator checks allowed enums and media consistency | Valid metadata is not a rendered quality guarantee (V04-V06) |
| Concrete runtime variants | frontend/config/uiDna.ts selects VITE_UI_DNA_PRESET, returns real sections/archetypes, sets datasets and media-ratio CSS variable; views read activeUiDna | These TypeScript presets plus CSS/markup genuinely affect composition (C06/C10-C12/C15/C18) |
| P4 output configuration | APPLY_UI_DNA writes config/ui-dna.yaml | No YAML loader or automatic synchronization to activeUiDna was found in the frontend/toolchain/executor (V14) |

It is neither merely documentation nor the sole source of quality. **The executable pages/CSS and actual preset activation** make it useful. Its planning YAML is not a magic page materializer. Do not restore its old domain-profile heuristics just to preserve spacing.

Validation also exists afterward: the workflow artifact validator checks UI enums/media consistency; the conversion validator inspects runtime executive chart sections/component/payload wiring; P6 checks real browser gutter/centering, overflow and repeated card/media geometry (V18-V20). These checks can detect particular defects. They do not prove that YAML preset selection reached the runtime or that a human finds the overall design superior. None was executed during this audit.

## 14. Product Planner Actual UI Role

P3 reads validated P1/P2 artifacts and policies, selects a profile/palette/density/archetype set, homepage sections, role landings, navigation intent, media opportunities, status/action presentation and analytics sources. It also preserves substantial business/traceability inventory unrelated to visual quality (V03-V06).

It does not physically copy the frontend or emit these complete Vue compositions. Inherited runtime pages already contain the visual grammar. The same Builder can choose among a bounded set of code compositions while binding customer logic, so **a separate Product Planner inference role is not necessary for the useful UI reuse behavior**.

## 15. Blueprint Actual UI Role

Blueprint captures page/navigation/role/entity/workflow intent and catalog template hints, then the adapter translates them into compatible modules, routes, role policy, build spec and a supported UI profile. Its current operational compatibility defaults include SERVICE_FIRST/SERVICE_HERO/DENSE_LIST/TECHNICAL_DETAIL/MINIMAL (V08/V09).

These choices influence metadata and generated surfaces; they do not establish automatic visual translation into every rich canonical page. The minimum reusable idea is page-shape selection, not Blueprint IDs, loss accounting, role compatibility or semantic graph machinery.

## 16. P4 Or Materializer Actual UI Role

P4 supplies physical inheritance, identity/config transformations, extension component generation, role/router integration and media/provider handoff. The useful UI behavior is primarily **copying mature runtime compositions and adapting their data-facing boundaries**. Its generic frontend generator is visibly weaker than the copied pages; config-only writes do not prove runtime composition changes (V10-V15/V17).

Do not port its generated Java/SQL/fixture/semantic pipeline for this visual problem.

## 17. Canonical Modules Actual UI Role

canonical-modules contains fourteen business capability/module directories (catalog, category, content, dashboard, feedback, forum, identity, media, notification-in-app, order, reservation, review, task, wallet-demo). They contain module.yaml/README metadata, dependencies, entities/statuses/actions/permissions, navigation/surfaces, media slots and acceptance hooks. They are **business reuse/mapping targets, not standalone complete Vue composition templates** (V16).

Their concrete UI implementations reside in the root frontend. Module selection can suppress/show existing surfaces, but recovering high-quality visual structures does not require the business module taxonomy.

## 18. Historical V1 Customer Similarity Evidence

See [Static Source Comparison](/Users/liuchenghan/Developer/canonical-business-template-blackbox/architecture-audits/v1-template-reuse-v2-migration-20261001T055448Z/SOURCE_COMPARISON.md) and [full hashes/path inventories](/Users/liuchenghan/Developer/canonical-business-template-blackbox/architecture-audits/v1-template-reuse-v2-migration-20261001T055448Z/source-comparison.json).

| Sample | Proven historical status | Source files | Shared current root paths | Exact shared files | Interpretation |
| --- | --- | ---: | ---: | ---: | --- |
| Pet-clinic archived pre-clean-restore snapshot | Real conversion/repair lineage; not claimed to be final accepted UI (H01/H02) | 118 | 68 | 60 | Strong literal copy preservation; extra customer/extension files added |
| Java Spring Boot A8 | Historical benchmark accepted, required acceptance 100% (H03) | 3 | 0 | 0 | Native JavaScript/HTML/CSS app; success without the canonical Vue tree |
| Rich Chinese B14 | Generated but NOT accepted; asset/environment blocker (H04) | 3 | 0 | 0 | Additional architectural contrast only; not an aesthetic-success sample |

Pet-clinic's fifteen inspected composition/shell focus files include thirteen exact matches and two changed files: styles.css 0.9346 and AppHeader.vue 0.9265 line-sequence ratios. The exact matches include UI DNA, both layouts, Hero, MegaMenu, Home, catalog/detail, Feedback, TaskWorkspace, dashboards, admin table and Login; the detailed table is authoritative for the exact count. Similarity against current root cannot establish the chronological direction of every shared later fix, but COPY_TEMPLATE establishes the direction of the generation mechanism.

No sampled frontend was started. Historical functional/visual gate PASS is not treated as proof of a human aesthetic comparison. The early service/lab/resort/grocery source gap prevents claiming that all early customers were examined.

## 19. Current V2 Builder Template Consumption

Selective extraction copied real root source, not screenshots alone. The fresh-run host copy_starter copies the current starter; CodexBuilder receives original requirements, deterministic checklist/operations, contracts and an **inlined UI_PATTERNS map**, then runs once in that copied workspace (F01-F06).

The live frontend includes shell, CSS, shared controls, Account/Users/Login patterns, DashboardChart and palettes. It has 44 source files, 36 shared root paths, 22 exact matches. Twelve complete root examples under docs/ui-reference are all byte-identical, but are **explicitly not runtime pages** because their old endpoints/media/module/locales dependencies are absent (F04). Builder is told to read/adapt these, not import them verbatim.

Thus V2 preserves ingredients and some complete identity/management pages, while reconstructing other customer compositions. Its prompt already says complete-page adaptation > components > Element Plus. Repeating that instruction or adding another reference-only pack is not the missing implementation.

## 20. Current V2 Finisher Template Consumption

Finisher begins only after executed functional PASS. The host preserves the accepted frontend, copies it into a frontend-only writable workspace, supplies requirements/checklist/operations/endpoints/tests/docs, copies six curated Product References with ten PNGs plus Vue sources, and copies ProductHero/OperationalHero/ContextHero and optional EntityImage/media helpers (F10-F14).

Native accepted-runtime screenshot input is **at most six PNG attachments from passing tests**; if none exist the stage records a limitation instead of guessing routes. A benchmark can separately capture a broader evidence set: V3 captured twelve BEFORE images (H05). This does not imply all twelve were passed into the native Finisher; the generic screenshots_from limit is six.

Media is host-acquired/localized with provenance, not obtained through a model network grant. Finisher may substantially regroup layout, cards/history/forms/sections and presentation code; src/api, stores, router, config, packages, smoke, backend and inputs are frozen. Post-edit host build, frontend runtime rebuild/reset, unchanged browser tests and Functional Floor decide regression PASS. They do not award aesthetic PASS (F10-F13).

It receives canonical/reference material as guidance, but its writable starting app remains **the Builder's existing frontend**, not a fully seeded canonical composition app.

## 21. Why V2 Can Still Look Worse

Concrete implementation differences, with aesthetic effects explicitly identified as inferences:

1. **Composition starting point:** missing live Home/catalog/detail/workspace/dashboard scaffolds require substantial reconstruction from reference-only pages whose dependencies must be replaced. Inference: more layout decisions and opportunities to lose section hierarchy (F04; comparison).
2. **Activation loss:** V2 applyUiDna sets palette variables and compact/small/flat, not data-nav/data-nav-tone/data-whitespace or page variants. Root's dark header selectors need DARK_HEADER or nav-tone=dark; header tokens alone do not activate them. Inference: a light header and compact rhythm can persist despite most CSS being retained (C01/C02/C06/F08).
3. **Header/navigation simplification:** V2 identity omits root mark/subtitle/account structure and passes one flat group. Root supports rich grouped role navigation with descriptions. Inference: less global identity/navigation hierarchy, even when links work (C08/C09/F09).
4. **Floor scope:** retained file names, imports, CSS anchors and styled controls suffice. The floor does not require actual section rhythm, per-page layout usage or visual fidelity (F07).
5. **Late Finisher limitations:** the Finisher can restructure the page but cannot edit frozen config/router. The UI DNA runtime omissions therefore cannot simply be corrected in config during that stage. Instructions to preserve CSS do not force preservation of complete compositions (F10/F12).
6. **V3 evidence boundary:** own MySQL OOM prevented AFTER browser/media/Functional Floor checks. Provider preview ports were blocked. Source edits/build PASS cannot prove rendered quality or Finisher's inspection of the edited runtime (H05).

V2 before-Finisher styles.css is still 0.9624 similar by lines to root and PublicLayout is exact. V3 source still has 19 exact shared files. Therefore **"V2 discarded canonical CSS/shell" is false**. Missing composition usage and activation are more specific hypotheses. Neither one static comparison nor an environmentally blocked run proves that the proposed migration will improve aesthetic quality.

## 22. Main Structural Sources Of Quality

Qualitative architectural ranking, not a numeric score:

| Priority | Contributor | Why |
| --- | --- | --- |
| First | Global shell, shared alignment and centered canvas | Every page inherits product identity and consistent edges, including plain Feedback |
| Next | Complete page information hierarchy and task-oriented composition | Form/history, current work/detail, browse/filter/results and restrained management each have distinct grammar |
| Next | Shared typography and spacing rhythm | Page/section/item hierarchy and intentional separation communicate structure without a Banner |
| Next | Consistent surfaces, controls and states | Forms, rows, cards, filters, empty/error/loading keep a coherent language across workflows |
| Supporting | Contextual media geometry | Images enhance recognizable entities/identity within an already intentional layout |
| Supporting | Grouped navigation and role/action presentation | Destinations and task context matter more than a list of database tables |
| Finishing | Palette, borders, radius and elevation | These support the above; they cannot repair missing composition alone |

Feedback is the clearest counterexample to "quality = Hero + pictures": its .split, shared heading, form controls, thin status/reply rows and empty state already make a coherent page (C13/C01/C05).

## 23. Was V1 Quality Primarily Template Preservation?

**PARTIALLY SUPPORTED.** For the early copy-conversion branch, literal preservation of mature visual source is strongly supported and is a credible explanation for retaining quality. For V1 as a whole, the hypothesis overgeneralizes: later accepted A8 did not inherit that source tree, and the audit lacks a controlled human-rated comparison across the original early customers.

Good UI is not proven by file identity alone. Preserved generic pages can be inappropriate for a domain, and generated extension surfaces can be plain or incompletely wired. This verdict separates the **proven reuse mechanism** from the **inferred aesthetic benefit**.

## 24. Minimum Reusable V1 Mechanism

**Physically seed runnable, domain-neutral complete composition code, then adapt it in the existing Builder call.** Keep V2's shell/toolchain/controls/CSS rather than extracting them again. Recover the relevant header/tone/spacing activation and complete page structures with old business dependencies removed once, at the starter boundary.

Use seven familiar page families as ordinary Vue source, not a new planner artifact, selector engine, page DSL, semantic catalog or validation graph. Existing login/account/management pages should be improved/reused, not duplicated by a second library.

## 25. Explicitly Do Not Restore

Semantic compiler, requirement graph, Product Planner inference role, Blueprint compatibility/loss accounting, canonical business module selector, generated binding architecture, multi-stage acceptance/evidence graph, P1-P8 orchestration, domain-specific profile heuristics, visual QA/judge agent or multi-agent UI pipeline. Do not copy the entire canonical repository/backend/routes/demo data. Do not use generic Blueprint pages as a UI-quality substitute.

## 26. Recommended Builder UI Responsibility

Builder starts from the seeded visual grammar, reads requirements, selects the nearest complete composition and domain-adapts its ordinary Vue source. Preserve shell/alignment/type/rhythm/media geometry; adapt entity/form/filter/status/data/API/action/role boundaries. Remove irrelevant sections/routes/content. Add a new shape only where a requirement genuinely does not fit.

The same Builder owns business functionality and demo content. Choosing a page family does not authorize inventing workflows, permission rules, seeded facts, public landing pages or image-management capabilities.

## 27. Does Preservation Reduce Builder Burden?

**Yes, conditionally.** It reduces simultaneous page-layout invention, control/state assembly, spacing/alignment decisions and reference-to-runtime dependency translation. Current V2 already reduces control-level work; the incremental saving is at the complete-composition level.

Simply copying current root pages verbatim would **increase** burden: Builder would need to remove module policy/locales/old APIs and business transactions. Neutralizing those dependencies once in the starter is essential. Cross-domain improvements remain an experiment, not a measured speed/token guarantee.

## 28. Recommended Finisher Responsibility

Inspect actual accepted-runtime screenshots and existing composition; make a small frontend presentation pass for real localized media, entity recognition, readable hierarchy/contrast/density, truthful current-vs-history emphasis and visible composition defects. Preserve functionality, required information/actions and role visibility.

Do not ask it to invent whole-app grammar or rescue an under-composed CRUD app. Responsive polish is optional context, not a new campaign blocker. Keep current business/API/oracle protections and independent post-edit browser regression. No second agent or aesthetic scoring stage is needed.

## 29. Keep Or Remove Finisher?

**OPTIONAL ONLY.** Builder should be able to produce a coherent usable UI before this stage. One opt-in Finisher call remains useful when real screenshots or acquired media reveal a concrete presentation opportunity; it should not be mandatory for every application to reach the design baseline.

## 30. Why Finisher Adds Value

It sees real accepted-runtime context rather than only source, and its timing supports host-localized legitimate media plus bounded stable-ID presentation mappings. Those inputs can help with visible contrast, crop, hierarchy and current-work emphasis that a first generation missed.

Costs include a second provider invocation, substantial source reading, rebuild/browser runtime work and regression risk from broad layout changes. V3 demonstrates why source/build success is not a rendered-quality guarantee. Finisher cannot compensate for every frozen config decision. Its benefit should be demonstrated, not assumed from the stage name.

## 31. Recommended Future Pipeline

```text
Original requirements
-> existing deterministic checklist/operations
-> physical domain-neutral composition starter
-> Builder x1: business implementation + composition adaptation
-> independent engineering/runtime + Functional Floor
-> existing Fixer <= 2 where authorized
-> FINAL FUNCTIONAL PASS with coherent baseline UI
-> optional lightweight Product Finisher x1
-> real frontend build/reset/unchanged browser + Functional Floor regression
-> human product review
-> existing delivery/restore boundary when authorized
```

No separate Planner/UI blueprint inference, aesthetic judge, automatic visual repair or new acceptance graph. Treat a human review as review, not a machine-created visual PASS. No extra stage should be inserted solely to serialize a composition choice that Builder can make in code.

## 32. Can Builder Select Without A Separate Planner?

**YES.** It already has requirements, operations, role/data context and complete source instructions. It can select Entry/Landing/Browse/Detail-Work/Form-Records/Dashboard/Management directly while implementing the app. A short code-level explanation in its existing summary is enough; no new authoritative UI plan file is required.

This removes neither functional truth nor required coverage. Selection affects presentation, not business semantics. Operational domains need not acquire a marketing homepage simply because Landing exists.

## 33. Copy Versus Reference

| Question | References only | Physical neutral runnable source |
| --- | --- | --- |
| Match to early V1 mechanism | Weaker match | Directly matches inherited default structure |
| Starting fidelity | Must recreate structure and usage | Starts with actual spacing/markup/state relationships |
| Model work | Read source, translate dependencies, reconstruct composition | Bind domain data/actions and remove irrelevant sections |
| Degradation opportunities | Missing wrappers, lost classes/activation, different hierarchy | Still possible through broad rewrites; narrower default edit surface |
| Semantic risk | Can imitate irrelevant content | High if copied raw; reduced by once-only neutralization |

Recommend **physical neutral runtime seeding as the primary path**, screenshots/source examples as supporting context. Never full-root copy. Current V2 already has strong reference instructions, making a prompts-only experiment unlikely to isolate the proposed mechanism.

## 34. What Must Remain Domain-Neutral

No laboratory nouns/imagery, pet/charging examples, old module/entity taxonomy, unrelated forum/wallet/rental flows, old API endpoints, default capability grants, fabricated records, canonical demo accounts beyond the explicitly supported neutral identity starter, Blueprint machinery or historical evidence in customer UI.

Retain visual relationships, not old business truth. Media uses real localized files/provenance or honest placeholders; representative photos must not claim to depict seeded locations. Required media CRUD remains real Builder/backend/API behavior, never a Finisher-only map. Examples should not silently become customer seed data.

## 35. What Is The Design Floor?

Design floor is a **preserved structural default**, not a pixel-perfect immutable clone:

| Protected default | Preserve | Legitimate adaptation |
| --- | --- | --- |
| Shell | Full identity, grouped overlay navigation, routed centered canvas | Customer identity, groups/destinations/actions and permissions |
| Global alignment | Shared public/admin widths, padding, min-width behavior | A central width/density change justified by actual task, not scattered page overrides |
| Type/rhythm | Shared heading/body hierarchy and section relationships | Central brand/type tokens, task-appropriate compact/expanded density |
| Surfaces/states | Consistent form/row/card/control geometry, loading/error/empty | Field/row structure, validations and truthful state messages |
| Compositions | Runnable wrappers/grids/sections/action placement | Relevant sections, ordering, data, actions and fit-based page family |
| Media | Bounded aspect ratio/crop and fallback | Actual local domain assets and honest record association |

Add only cheap code/DOM checks for these contracts when implementing; do not turn them into a visual judge or large DSL. Do not make entire page files immutable: domain adaptation necessarily changes their scripts/templates. Low-freedom infrastructure and flexible data-facing composition can coexist.

## 36. Builder Must Remain Free To Adapt

Routes, role visibility, labels/language, API calls, fields, filters, columns, validation, state transitions, demo data, section ordering/priorities, images, management density, no-image variants and genuinely missing task structures. Navigation must follow user goals, not canonical table names. Required information and functionality outrank superficial similarity.

It may depart from a composition with an ordinary explanation tied to requirements; no new approval/inference stage. Removing irrelevant canonical scope is required, not a visual regression.

## Migration Options: Shared Comparison

Provider counts below describe normal role invocations, not calls made by this audit. Existing functional repair remains bounded separately; no new visual repair loop is proposed. Ratings are qualitative, without numeric quality scores.

| Option | UI fidelity | Builder / Finisher burden | Provider calls | Complexity / regression risk | Generality / effort |
| --- | --- | --- | --- | --- | --- |
| A: current V2, stronger Finisher | Reference-led; baseline still reconstructed | Builder still solves composition; Finisher increasingly rescues it | Builder + optional/mandatory Finisher; escalating calls must not be added | Simple initial change, growing late redesign and functional regression risk | Broad prompting, cheap initially; weak isolation of the inheritance hypothesis |
| B: seeded Builder + light optional Finisher | Stronger inherited default, still domain-adaptable | Builder mostly binds/adapts; Finisher handles concrete rendered/media gaps | Builder; at most one optional Finisher; existing Fixer budget unchanged | Small starter boundary; neutralization/activation tests needed | Domain-neutral page families; moderate bounded extraction work |
| C: seeded Builder only | Same baseline inheritance; no late rendered correction | More media/context finishing on Builder | Builder; no Finisher | Simplest runtime/cost; defects visible only to host/human may remain | General; same starter work, less finishing support |
| D: restore V1 UI pipeline | Literal copying strong; metadata/materialization gaps remain | Multiple semantic roles plus P4 and adaptation | Additional planner/semantic roles depending path | High complexity, semantic drift and old module/runtime coupling | Poor fit for current V2 objective; high implementation/revalidation effort |
| E: activate richer shell only | Improves global identity/rhythm, not missing page shapes | Builder still reconstructs browse/work/detail | Existing call count | Smallest edit, but partial experiment with a likely composition ceiling | General and low effort; useful component of B, not complete answer |

## 37. Option A Assessment

Keep current V2 and make Finisher more powerful: **not recommended as the next experiment**. V3 already permits substantial restructuring and supplies rich references/Hero/media helpers. Increasing instruction length or authority cannot establish a stronger starting composition, and increases the risk of late changes after functionality is accepted (F10/F12). No controlled evidence proves that another escalation will close the gap.

## 38. Option B Assessment

Template-preserving Builder + lightweight optional Finisher: **recommended**. It targets the actual proven early V1 mechanism without copying the old runtime system. Existing foundations remain; complete neutral page code and visual activation become defaults. This moves coherent UI into the first generation instead of requiring rescue, while retaining rendered/media finishing where it is useful.

## 39. Option C Assessment

Template-preserving Builder only: a credible lowest-cost alternative. It has the same source-preservation benefit and removes a provider role. However, it discards the useful accepted-runtime screenshot/media timing advantage before evidence shows that Builder consistently needs no such correction. Keep Finisher opt-in rather than permanently remove it now.

## 40. Option D Assessment

Restore V1: **reject**. Business semantic mapping, compatibility artifacts, planning roles, materialization IR and P1-P8 validation are unnecessary to seed Vue composition source. The audit also found YAML/runtime disconnects and generic generated surfaces. Recreating that architecture is neither the smallest change nor an established UI-quality solution.

## 41. Recommended Option

**OPTION B, with Finisher OPTIONAL ONLY.** Implement only the neutral runnable composition/activation boundary and use the current Builder and functional pipeline. Do not add another inference role or make visual polishing a prerequisite for customer functionality.

## 42. Smallest Next Implementation Experiment

Recommend exactly one task: **IMPLEMENT_FACTORY_V2_RUNNABLE_CANONICAL_COMPOSITION_STARTER**.

Bounded scope for that future task:

1. Retain current physical shell/CSS/shared components/identity starter; restore intentional header tone/group geometry and task-appropriate global rhythm without V1 profile heuristics.
2. Expose seven ordinary Vue composition families above as runnable neutral source, reusing existing Entry/Account/Users pages where they already fit. Add only the missing complete browse/detail-work/form-record/dashboard/landing structures. Use existing props/slots/components and explicit local demo fixtures for starter verification, not a new runtime page-selection schema. Do not enable unrelated routes in customers merely to exhibit templates.
3. Remove old endpoints/locales/module/role/media dependencies once at extraction. The seeded source must compile under the existing V2 identity starter. Do not copy the TaskWorkspace .split-grid oversight as a validated two-pane layout.
4. Update the existing Builder instruction to adapt this live code and remove irrelevant sections, rather than reconstruct root examples. No extra provider call, Planner, Blueprint, binding or acceptance artifact.
5. Keep current Finisher protections and maximum one opt-in invocation; do not expand Finisher authority in this experiment. Add focused starter/render/shell and semantic-leak checks, keeping functional coverage unchanged.
6. After implementation is separately authorized, run **one fresh clean charging benchmark** using unchanged customer requirements/checklist/functional truth. Capture the Builder's functional-PASS UI **before any Finisher**, then optionally use the same existing Finisher. Compare with canonical and preserved current V2 evidence through human review; do not add a scoring agent.

This is one implementation-and-measurement experiment, not several recommended tasks. Nothing in this scope was implemented or run during this audit.

## 43. Evidence To Prove Or Disprove The Hypothesis

Proving evidence would be: Builder runtime uses selected seeded compositions; header/canvas/rhythm activation survives; customer labels/routes/APIs/actions are real and old-domain leaks are absent; before-Finisher rendered Entry/Browse/Current Work/plain Form-Records/Admin surfaces retain coherent hierarchy; unchanged functional floor still passes; human review prefers the inherited baseline without requiring full redesign. Similarity should be checked at the structural boundary, not used to reward copying customer-irrelevant content.

Disproving/limiting evidence would be: neutral seeding requires repeated old-business cleanup; Builder routinely abandons it; functional correctness or domain fit falls; source similarity is high but rendered hierarchy remains weak; or source references alone deliver equally good UI with less work. Provider time/tokens and diff scope can show burden, but one benchmark cannot prove generality. No automatic aesthetic PASS should be inferred from build/tests or reuse ratios.

The future experiment should isolate runnable seeding rather than simultaneously changing model, requirements, acceptance, reference pack and Finisher power. An environment failure with no AFTER capture is neither a visual proof nor a disproof.

## 44. Calls And Execution

Provider calls = 0
Builder calls = 0
Fixer calls = 0
Finisher calls = 0
Customer generations = 0
Benchmarks = 0
Customer runtimes started = 0
Tests/builds executed = 0
AI-generated images = 0

Only local read-only source/history inspection and audit-local evidence/report generation occurred.

## 45. Preservation And Edits

Customer source edits = 0
Framework production edits = 0
V1 edits = 0
Factory V2 edits = 0
Canonical root frontend/backend edits = 0
Historical evidence/requirements edits = 0
Migration implemented = NO

The [preservation result](/Users/liuchenghan/Developer/canonical-business-template-blackbox/architecture-audits/v1-template-reuse-v2-migration-20261001T055448Z/preservation-result.json) records the before/after protected repository comparison, including Git HEAD/tracked/staged-diff identity. The baseline contains 69,339 files. The guard excludes this exact audit directory and generated .git/node_modules/target/dist/__pycache__/.venv/venv directories; it includes historical run evidence and test-results. Scope is explicit, not a claim that every dependency/build artifact or all external disk state was hashed. Selected external A8/B14 frontend source manifests were also read twice and matched. No write/command targeted their source.

Final protected comparison = PASS: 69,339 files before and after, zero changed paths, Git identity unchanged. git diff --check also passed. Existing dirty/untracked production state was neither reverted nor normalized.

## 46. Exact Audit Files Created

Only directory created/modified:

`/Users/liuchenghan/Developer/canonical-business-template-blackbox/architecture-audits/v1-template-reuse-v2-migration-20261001T055448Z`

| File in that directory | Purpose |
| --- | --- |
| preservation.py | Audit-local protected identity collector; no production import/execution |
| preservation-before.json | Protected baseline |
| preservation-after.json | Protected ending snapshot |
| preservation-result.json | Exact changed-path/Git identity comparison |
| compare_sources.py | Read-only frontend path/hash/similarity collector |
| source-comparison.json | Source manifests, hashes, paths and focus-file comparisons |
| SOURCE_COMPARISON.md | Human-readable comparison tables |
| collect_evidence.py | Read-only bounded source-excerpt collector |
| source-evidence.json | 65 source excerpts with path/line/file SHA256 |
| EVIDENCE_INDEX.md | Absolute clickable source references |
| AUDIT_V1_CANONICAL_TEMPLATE_REUSE_AND_DESIGN_V2_MIGRATION_REPORT.md | This 46-item report and migration design |
| machine-result.json | Final audit verdict, limits, zero-call/edit accounting and preservation result |

## Terminal State

Audit/design complete. Recommendation **not implemented**. No benchmark/provider/runtime work started. STOP.
