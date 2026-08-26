# P1 Requirement Compilation

Purpose: convert raw customer input into `customer-requirements.yaml`, describing what the customer wants.

Inputs: raw requirements, optional clarifications, optional non-negotiable constraints.

Outputs: `customer-requirements.yaml`, `requirement-assumptions.md`, `requirement-conflicts.md`, `requirement-unresolved.md`.

Schema: `requirement-workflow/schemas/customer-requirements.schema.yaml`.

Gates: schema valid, ambiguities recorded, conflicts recorded, implementation decisions absent, mandatory locale/deployment constraints known or explicitly unresolved.

Policies: `CANONICAL_REQUIREMENT_MAPPING_POLICY.md`, `requirement-workflow/DEFAULT_DECISION_POLICY.md`.

Failure classes: `MISSING_REQUIREMENT`, `REQUIREMENT_CONFLICT`, `REQUIREMENT_AMBIGUOUS`, `WORKFLOW_STATE_CONFLICT`, `LOCALE_CONSTRAINT_UNKNOWN`.

Handoff: P2 Canonical Mapping. P1 must not choose Canonical modules, UI DNA presets, Java classes, or reuse classifications.

