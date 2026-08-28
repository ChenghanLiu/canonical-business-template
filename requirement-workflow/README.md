# Canonical Conversion Workflow V1

Canonical Conversion Workflow V1 turns the existing prompt-driven conversion process into a phase-based, machine-readable contract. It is additive standardization: it does not change runtime Java, Vue, migrations, Docker behavior, or customer projects by itself.

Top-level contract:

- `requirement-workflow/workflow/canonical-conversion-v1.yaml`

## Why This Exists

The Canonical Template already has runtime modules, UI DNA, localization policy, Demo Media Seeder, Executive Charts, role-surface rules, validators, and regression material. V1 organizes those pieces into explicit phases, schemas, gates, failure classes, repair ownership, and human-review boundaries so future agents can operate from artifacts instead of rereading a giant prompt.

## Phase Flow

```mermaid
flowchart TD
  P1[P1 Requirement Compilation] --> P2[P2 Canonical Mapping]
  P2 --> P3[P3 Product Planning]
  P3 --> P4[P4 Conversion Implementation]
  P4 --> P5[P5 Static Validation]
  P5 --> P6[P6 Runtime Validation]
  P6 --> P7[P7 Auto-Fix / Repair Loop]
  P7 --> P1
  P7 --> P2
  P7 --> P3
  P7 --> P4
  P7 --> P5
  P7 --> P6
  P6 --> P8[P8 Human Acceptance]
  P7 --> P8
```

## The 8 Phases

| Phase | Purpose | Primary Output |
| --- | --- | --- |
| P1 Requirement Compilation | Normalize what the customer wants. | `customer-requirements.yaml` |
| P2 Canonical Mapping | Map requirements to Canonical modules, roles, capabilities, surfaces, and data scope. | `canonical-mapping.yaml`, `role-capability-matrix.yaml` |
| P3 Product Planning | Plan product presentation, UI DNA, terminology, media, demo data, charts, and landings. | `product-plan.yaml` |
| P4 Conversion Implementation | Produce a runnable customer project from validated P1-P3 artifacts. | `execution-plan.yaml`, `execution-journal.yaml`, `execution-result.yaml` |
| P5 Static Validation | Validate artifacts and source/config without runtime. | `validation-static.yaml` |
| P6 Runtime Validation | Verify tests, builds, Docker, login matrix, browser role surfaces, media, persistence, and charts. | `validation-runtime.yaml` |
| P7 Auto-Fix / Repair Loop | Route failures to the owning phase with bounded retries. | `repair-plan.yaml`, `repair-result.yaml` |
| P8 Human Acceptance | Human review of business correctness, usability, realism, media relevance, and product feel. | `human-acceptance.yaml` |

## Separation Rule

V1 keeps three questions separate:

- P1 asks: what does the customer require?
- P2 asks: how does Canonical implement or extend it?
- P3 asks: how should the product look and present itself?

P1 must not contain `DIRECT_REUSE`, `DOMAIN_EXTENSION`, UI DNA presets, Canonical module IDs, Java classes, or implementation architecture.

## Schemas

- `requirement-workflow/schemas/customer-requirements.schema.yaml`
- `requirement-workflow/schemas/canonical-mapping.schema.yaml`
- `requirement-workflow/schemas/role-capability-matrix.schema.yaml`
- `requirement-workflow/schemas/module-selection.schema.yaml`
- `requirement-workflow/schemas/domain-extension-plan.schema.yaml`
- `requirement-workflow/schemas/canonical-escape-plan.schema.yaml`
- `requirement-workflow/schemas/mapping-result.schema.yaml`
- `requirement-workflow/schemas/product-plan.schema.yaml`
- `requirement-workflow/schemas/customer-build-spec.schema.yaml`
- `requirement-workflow/schemas/execution-plan.schema.yaml`
- `requirement-workflow/schemas/execution-journal.schema.yaml`
- `requirement-workflow/schemas/execution-result.schema.yaml`
- `requirement-workflow/schemas/validation-result.schema.yaml`
- `requirement-workflow/schemas/human-acceptance.schema.yaml`

Schema version: `1`.

## Policy Index

Existing docs remain authoritative and are indexed by phase in:

- `requirement-workflow/policy-index.yaml`

This avoids duplicating policy text while making phase ownership machine-readable.

## Validation

Artifact validator:

```bash
python3 requirement-workflow/tools/validate_workflow_artifacts.py \
  --fixture requirement-workflow/fixtures/valid-ski-v1
```

Invalid fixture example:

```bash
python3 requirement-workflow/tools/validate_workflow_artifacts.py \
  --fixture requirement-workflow/fixtures/invalid
```

The validator checks:

- workflow manifest completeness
- schema shape
- controlled status/severity vocabulary
- P1 forbidden implementation leakage
- role references
- unmapped requirement references
- disabled module surfaces/charts
- high-media plans without media opportunities
- P4 execution plan/journal/result integrity
- phase transition validity
- repair routing

## Fixtures

- `requirement-workflow/fixtures/valid-ski-v1/`: normalized split V1 fixtures derived from the Ski Resort regression material.
- `requirement-workflow/fixtures/invalid/`: intentionally invalid artifacts used by validator tests.
- `requirement-workflow/validation/ski-resort-operations/`: legacy mixed-stage Ski Resort regression package.
- `requirement-workflow/validation/ski-resort-operations/LEGACY_FIXTURE_CLASSIFICATION.md`: explains which fields belong to P1, P2, and P3.

## Repair Model

Failure classes and default repair ownership live in the workflow manifest. Repair levels are controlled:

- `SAFE_AUTO_FIX`
- `CONDITIONAL_AUTO_FIX`
- `HUMAN_REQUIRED`

Automatic repair is bounded to 3 iterations. After that the workflow enters `MANUAL_REVIEW_REQUIRED`.

## What Is Not Automated Yet

V1 does not implement:

- Codex API calls
- model routing
- background orchestration
- an automatic browser agent
- a fake "read all Markdown and send one giant prompt" orchestrator

P1, P2, P3, P4, P5, P6, and P7 now have focused CLIs. Final orchestration is still not complete.

## Future Agent Boundary

Future components can now be built against stable artifacts:

- Requirement Compiler
- Canonical Mapper
- Product Planner
- Conversion Executor
- Validation Runner
- Repair Agent
- Human Acceptance Handoff
- Orchestrator

Target future UX, not implemented in this pass:

```bash
canonical build customer-project.yaml
```

The recommended next step is Requirement Compiler V1: generate `customer-requirements.yaml` from raw input and validate it with the V1 schema before any mapping or implementation begins.

## Automated P1

Requirement Compiler V1 now automates P1 only:

- `requirement-workflow/compiler/requirement_compiler.py`
- `requirement-workflow/compiler/README.md`

It accepts raw `.md`/`.txt` requirements, produces P1 artifacts under a run directory, validates `customer-requirements.yaml`, evaluates P1 semantic gates, and stops at P2 handoff. The remaining phases are still contract-defined but not automated by this component.

## Automated P2

Canonical Mapper V1 now automates P2 only:

- `requirement-workflow/mapper/canonical_mapper.py`
- `requirement-workflow/mapper/README.md`

It consumes P1 PASS `customer-requirements.yaml`, produces P2 mapping artifacts, validates coverage and cross-artifact consistency, blocks P3 on conflicts or blocking escapes, and refuses to perform product planning or customer code generation.

## Automated P3

Product Planner V1 now automates P3 only:

- `requirement-workflow/planner/product_planner.py`
- `requirement-workflow/planner/README.md`

It consumes P1/P2 PASS artifacts, produces `product-plan.yaml`, `customer-build-spec.yaml`, and `planning-result.yaml`, validates maintained UI DNA and planning gates, blocks P4 on planning failures, and refuses media acquisition or customer code generation.

## Automated P4

Canonical Conversion Executor V1 now automates P4 only:

- `requirement-workflow/executor/conversion_executor.py`
- `requirement-workflow/executor/README.md`

It consumes P1/P2/P3 PASS artifacts, requires an explicit safe `--output`, copies the Canonical Template source into a new customer project, materializes deterministic configuration and extension plans, records fixture/provider media provenance, and writes `execution-plan.yaml`, `execution-journal.yaml`, and `execution-result.yaml`. It refuses unsafe outputs, upstream non-PASS artifacts, source mutation, unsupported UI DNA, and build-spec conflicts. It does not perform formal P5/P6/P7 validation, autofix, human acceptance, or final orchestration.

## Automated P7

Canonical P7 Repair Agent V1.10 now automates bounded customer-code repair only:

- `requirement-workflow/repair/repair_agent.py`
- `requirement-workflow/repair/README.md`

It consumes structured P5/P6 repair handoffs, applies only authorized `CUSTOMER_CODE` repairs, preserves transactional rollback, and keeps repairs only pending full revalidation. V1.10 preserves exact single-check replay through the same P6 BrowserSample pipeline used by full P6, requires DOM target propagation for accessibility KEEP, and selects Element Plus input/select/upload accessible-name repairs only from rendered-DOM-proven strategies.

## Delivery Sanitization

Delivery Artifact Policy V1 adds the rule that Canonical internal artifacts are not customer deliverables.

- Policy: `requirement-workflow/DELIVERY_ARTIFACT_POLICY.md`
- Schema: `requirement-workflow/schemas/delivery-manifest.schema.yaml`
- Tool: `requirement-workflow/tools/prepare_customer_delivery.py`

This is integrated into the existing workflow without adding a ninth phase: P4 classifies artifacts, P5/P6 verify runtime dependency safety, and P8 owns sanitized delivery handoff. The sanitizer creates a staging copy and does not mutate the source project.
