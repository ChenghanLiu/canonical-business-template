# P5 Static Validation

Purpose: validate source/config/workflow artifacts without runtime interaction.

Inputs: customer project source tree, `customer-build-spec.yaml`, workflow artifacts.

Output: `validation-static.yaml`.

Schema: `requirement-workflow/schemas/validation-result.schema.yaml`.

Gates: schema validation passes, localization scan complete, demo media scan complete, conversion validator complete, generated images absent, required media coverage present, known dead-surface evidence absent, required charts present, delivery manifest valid, runtime dependency exclusions reviewed.

Policies: `LOCALIZATION_ACCEPTANCE.md`, `DEMO_MEDIA.md`, `CANONICAL_REQUIREMENT_MAPPING_POLICY.md`, `EXECUTIVE_DASHBOARD_CHARTS.md`, `VISUAL_QA_CHECKLIST.md`.

Failure classes: `SCHEMA_INVALID`, `LOCALIZATION_LEAK`, `GENERATED_DEMO_IMAGE`, `MEDIA_PLAN_INSUFFICIENT`, `EXECUTIVE_CHART_MISSING`, `DEAD_SURFACE`, `ARCHITECTURE_LAYER_COLLAPSE`, `INVALID_DELIVERY_MANIFEST`, `DELIVERY_RUNTIME_DEPENDENCY_MISSING`.

Handoff: P6 Runtime Validation or P7 Repair Loop.

Delivery responsibility: validate that proposed delivery exclusions do not remove files referenced by runtime/build configuration.
