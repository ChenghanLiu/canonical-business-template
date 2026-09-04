# Black-Box Agentic V1 Reuse Audit

Repository audited:

`/Users/liuchenghan/Developer/canonical-business-template-blackbox`

Initial repository gate:

- `pwd`: `/Users/liuchenghan/Developer/canonical-business-template-blackbox`
- `git status`: clean on `main`, up to date with `origin/main`
- `git fsck --full`: no output, no errors

## Classification Key

- KEEP: use substantially as-is.
- KEEP_AND_SIMPLIFY: preserve the useful boundary or logic, remove ceremony or internal-shape assumptions.
- REBUILD: replace with a simpler black-box counterpart.
- REMOVE: retire from the new primary path.
- NOT_RELEVANT: not central to V1.

## Subsystem Audit

| Component/path | Current purpose | Classification | Reason | Reuse plan |
| --- | --- | --- | --- | --- |
| `requirement-workflow/compiler/*` | P1 raw requirement compilation into structured customer intent | KEEP_AND_SIMPLIFY | Useful intake, actor/workflow/entity extraction, conflict handling, and traceability. Current output is not the final acceptance truth. | Reuse intake and normalization concepts to produce or feed the Acceptance Plan. |
| `requirement-workflow/semantic-blueprint/*` | Semantic Blueprint V1, semantic compression, role/capability/entity/workflow interpretation | KEEP_AND_SIMPLIFY | Useful for understanding open-world requirements and avoiding atomic-row explosion. Too broad if treated as runtime implementation contract. | Reframe as Requirements Understanding feeding atomic acceptance obligations. Preserve semantic compression and source refs. |
| `requirement-workflow/tools/blueprint_validation_contract.py` | Shared Blueprint validation expectations and P5/P6 helpers | KEEP_AND_SIMPLIFY | Contains useful shape validation and fail-closed normalization. Also exposes the old tendency to make validators reason about materialized internals. | Keep validation helpers for acceptance-plan shape and traceability. Remove runtime-interface ownership from primary acceptance. |
| `requirement-workflow/mapper/*` | Canonical module and role mapping | REBUILD | P2-style mapping is too implementation-template centered for black-box acceptance. | Replace primary role with acceptance planning and optional module suggestions. |
| `requirement-workflow/planner/*` | Product planning, UI DNA, media, demo data, build spec | KEEP_AND_SIMPLIFY | UI/product planning is useful, but should become a lightweight UI Design Brief and generation constraints. | Reuse fields for product identity, locale, media expectations, UI direction, and demo/setup needs. |
| `requirement-workflow/executor/conversion_executor.py` | P4 customer project materialization | REBUILD | Current P4 is tied to canonical materialization and compatibility artifacts. V1 should allow Codex freer customer-system generation within workspace boundaries. | Rebuild as a Codex generation runner with frozen inputs, customer workspace boundary, and source identity capture. |
| `requirement-workflow/executor/providers.py` | Provider boundary for media/code materialization | KEEP_AND_SIMPLIFY | Provider boundaries are useful and testable. Current code-generation provider is too operation-materialization specific. | Keep provider-boundary idea for Codex CLI invocation, media acquisition, and adapter generation. |
| Codex-managed auth/provider concept in docs | Lets local Codex CLI generate code without OpenAI API key | KEEP | Matches new requirement. | Preserve as the default coding-agent integration. |
| `requirement-workflow/validator/validation_agent.py` | P5 static/runtime validator, source checks, role fidelity, build, runtime probes | REBUILD | Useful evidence patterns exist, but primary validation still scans source, routes, modules, role policies, and expected internals. | Split into build/runtime preflight plus black-box API acceptance runner. Make source checks diagnostic only. |
| `requirement-workflow/visual-validator/visual_qa_agent.py` | P6 browser and visual QA with screenshots, console/network, Docker probes | KEEP_AND_SIMPLIFY | Real browser evidence, viewport sampling, console/network capture, and screenshots are central. It still carries old Blueprint/role-context assumptions. | Reuse Playwright/browser collection and visual checks. Drive it from Acceptance Plan plus UI Design Brief. |
| `requirement-workflow/repair/repair_agent.py` | P7 bounded customer-code repair with rollback and fresh replay | KEEP_AND_SIMPLIFY | Strong boundary and transaction model. Too specialized around Element Plus accessibility and historical P6 evidence. | Keep max-2 repair, customer-only scope, rollback, source/runtime freshness. Simplify finding ownership and replay contracts. |
| `requirement-workflow/delivery/delivery_agent.py` | P8 sanitized delivery copy/archive | KEEP_AND_SIMPLIFY | Delivery boundary and leak/secret filtering are valuable. Historical Canonical terms can be simplified for V1. | Reuse sanitizer and archive verification, with accepted source hash as delivery identity. |
| `requirement-workflow/tools/prepare_customer_delivery.py` | Copy/filter sanitizer, non-mutating delivery staging | KEEP | Directly matches portable delivery needs. | Keep as base sanitizer. Update later only for V1 artifact names. |
| `requirement-workflow/orchestrator/workflow_orchestrator.py` | P1-P8 orchestration, phase registry, resume, repair routing | REBUILD | Good phase-runner ideas, but too tied to old P1-P8 semantics and large handoff artifacts. | Rebuild a smaller runner around plan freeze, generation, build, API, browser, visual, repair, delivery. |
| `requirement-workflow/baselines/v2-generalization/*` and `verify_v2_baseline.py` | Frozen framework hash governance | KEEP_AND_SIMPLIFY | Framework boundary protection is useful, but baseline ceremony should not dominate normal runs. | Keep for framework development and release gating. Use simpler source hash checks during customer runs. |
| `requirement-workflow/tools/validate_workflow_artifacts.py` | Artifact schema and transition validation | KEEP_AND_SIMPLIFY | Useful for schema validation and required artifact presence. Current phase contract is old. | Reuse schema validation patterns for Acceptance Plan and evidence bundles. |
| `requirement-workflow/schemas/*` | Machine-readable old artifacts | KEEP_AND_SIMPLIFY | Existing schemas show useful conventions. Too many artifacts for V1. | Add one Acceptance Plan schema and one Evidence/Result schema later. Retire old schemas from primary path. |
| `UI_DNA.md`, `UI_SYSTEM.md`, `UI_CONVERSION_RULES.md`, `VISUAL_QA_CHECKLIST.md` | UI foundation, variation rules, quality standards | KEEP_AND_SIMPLIFY | Strong quality foundation and diversity rules. Needs reframing from fixed template to design system. | Reuse as Canonical UI Design System / Quality Foundation plus UI Design Brief input. |
| `frontend/src/components/ui/*` | Reusable UI primitives, upload/media/list/table/form/layout states | KEEP | Valuable quality floor and implementation accelerator. | Provide to Codex as reusable component library, not mandatory page composition. |
| `frontend/src/config/uiDna.ts`, `config/ui-dna.yaml` | UI tokens, presets, archetypes | KEEP_AND_SIMPLIFY | Useful design vocabulary, but V1 should not require identical page layout. | Reuse tokens and archetype vocabulary for UI brief and visual QA diversity checks. |
| `canonical-modules/*` | Reusable business module descriptions | KEEP_AND_SIMPLIFY | Useful implementation accelerators, not acceptance truth. | Offer as optional generation library. Do not validate acceptance by module presence alone. |
| Runtime role handoff/manifests | Role mapping from semantic roles to generated runtime roles | REMOVE_FROM_PRIMARY_PATH | This became a brittle internal-shape contract. | Authorization is proven through actors in black-box tests and generated adapters. |
| Runtime DTO/controller/source scanners | Discover generated internals through regex/source parsing | REMOVE_FROM_PRIMARY_PATH | Violates observable-behavior principle and expands into DSL work. | Keep only for diagnostics when black-box evidence fails. |
| Static endpoint assumptions in `MODULE_EXPECTATIONS` | Hard-coded route/API expectations per canonical module | REMOVE_FROM_PRIMARY_PATH | Fails equivalent implementations with different routes. | Replace with generated adapter manifest plus runtime execution evidence. |
| Large ceremonial reports and exact-line governance | Historical audit completeness | KEEP_AND_SIMPLIFY | Useful during framework development, too heavy for normal runs. | Keep machine evidence. Human run summary should be short. |

## Reuse Summary

Best reusable assets:

- requirement understanding and Semantic Blueprint concepts
- Codex provider boundary
- framework/workspace protection
- Docker and runtime probes
- build/test execution wrappers
- browser evidence capture
- visual QA checklist
- UI design system primitives
- bounded repair transaction safety
- delivery sanitizer and archive verification

Primary rebuild areas:

- P5 validator as source/module/runtime-shape checker
- customerInterfaceHandoff and role-runtime DSLs
- old orchestrator phase semantics
- response-wrapper/interface modeling
- source scanner authority

