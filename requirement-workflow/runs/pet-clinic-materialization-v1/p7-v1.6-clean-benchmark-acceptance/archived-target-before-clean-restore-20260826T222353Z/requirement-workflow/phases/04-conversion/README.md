# P4 Conversion Implementation

Purpose: produce a runnable customer project from validated P1/P2/P3 artifacts and Canonical Template source.

Inputs: `customer-requirements.yaml`, `canonical-mapping.yaml`, `role-capability-matrix.yaml`, `product-plan.yaml`, Canonical Template source.

Outputs: customer project source tree, `execution-plan.yaml`, `execution-journal.yaml`, `execution-result.yaml`, `customer-build-spec.yaml`, `delivery-manifest.yaml`.

Schemas: `requirement-workflow/schemas/customer-build-spec.schema.yaml`, `requirement-workflow/schemas/execution-plan.schema.yaml`, `requirement-workflow/schemas/execution-journal.schema.yaml`, `requirement-workflow/schemas/execution-result.schema.yaml`.

Gates: execution result PASS, execution journal complete, no unowned reinterpretation of requirements, module toggles match mapping, reuse/extensions/escapes recorded, build spec valid, generated artifacts classified for delivery.

Policies: `requirement-workflow/ARCHITECTURE_PRESERVATION_RULES.md`, `TEMPLATE_GUIDE.md`, `MEDIA_GUIDE.md`.

Failure classes: `EXECUTION_INPUT_INVALID`, `EXECUTION_UPSTREAM_NOT_PASS`, `EXECUTION_SPEC_CONFLICT`, `EXECUTION_OUTPUT_UNSAFE`, `EXECUTION_OPERATION_FAILED`, `EXECUTION_DOMAIN_EXTENSION_FAILED`, `EXECUTION_ROLE_POLICY_FAILED`, `EXECUTION_UI_DNA_UNSUPPORTED`, `EXECUTION_LOCALIZATION_FAILED`, `EXECUTION_DEMO_DATA_FAILED`, `EXECUTION_MEDIA_UNRESOLVED`, `EXECUTION_MEDIA_SEMANTIC_MISMATCH`, `EXECUTION_ANALYTICS_FAILED`, `EXECUTION_BUILD_FAILED`, `EXECUTION_SMOKE_FAILED`, `EXECUTION_SOURCE_MUTATED`, `BUILD_FAILURE`, `BROKEN_MEDIA_BINDING`, `AUTH_LOGIN_FAILURE`, `IMPLEMENTATION_DEVIATION_UNRECORDED`, `ARCHITECTURE_LAYER_COLLAPSE`, `INVALID_DELIVERY_MANIFEST`.

Handoff: P5 Static Validation. P4 raises issues back to P1/P2/P3 when artifacts are incomplete instead of silently improvising business behavior.

Delivery responsibility: classify generated source, runtime config, docs, and internal artifacts in `delivery-manifest.yaml`. P4 does not delete internal evidence; it records what is deliverable.
