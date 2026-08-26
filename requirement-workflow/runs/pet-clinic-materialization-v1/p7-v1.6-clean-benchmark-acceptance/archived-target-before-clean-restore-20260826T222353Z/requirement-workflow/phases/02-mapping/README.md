# P2 Canonical Mapping

Purpose: map P1 customer requirements to Canonical modules, configuration, extensions, role capabilities, data scope, and surfaces.

Inputs: `customer-requirements.yaml`.

Outputs: `canonical-mapping.yaml`, `role-capability-matrix.yaml`, `module-selection.yaml`, `domain-extension-plan.yaml`, `canonical-escape-plan.yaml`.

Schemas: `requirement-workflow/schemas/canonical-mapping.schema.yaml`, `requirement-workflow/schemas/role-capability-matrix.schema.yaml`.

Gates: every required capability mapped, modules enabled/disabled, role capabilities owned, workflow actions mapped, escape hatches documented, no unsupported requirement ignored, no unintended persona inheritance, `NO CAPABILITY -> NO SURFACE`.

Policies: `CANONICAL_REQUIREMENT_MAPPING_POLICY.md`, `GOLDEN_MASTER_FEATURE_MATRIX.md`, `GOLDEN_MASTER_ROLE_JOURNEYS.md`.

Failure classes: `UNMAPPED_REQUIREMENT`, `CANONICAL_ESCAPE_REQUIRED`, `ROLE_CAPABILITY_AMBIGUOUS`, `MODULE_MAPPING_CONFLICT`, `STATUS_MAPPING_CONFLICT`, `DATA_SCOPE_UNRESOLVED`, `DEAD_SURFACE`.

Handoff: P3 Product Planning. P2 must not decide visual tone, page composition, or media aesthetics.

Automation: Canonical Mapper V1 is implemented at `requirement-workflow/mapper/canonical_mapper.py`. It runs P2 only, writes `mapping-result.yaml`, supports fixture/offline and live-compatible model modes, and blocks P3 when P1 did not pass, coverage fails, a critical escape requires review, or P3/P4 leakage appears.
