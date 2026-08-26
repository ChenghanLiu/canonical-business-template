# P8 Human Acceptance

Purpose: human evaluation of product correctness, realism, usability, visual quality, media relevance, copy quality, delivery cleanliness, and remaining warnings after machine gates.

Inputs: `customer-build-spec.yaml`, `validation-static.yaml`, `validation-runtime.yaml`, browser QA evidence, `delivery-manifest.yaml`.

Outputs: `human-acceptance.yaml`, sanitized customer delivery, `delivery-report.yaml`.

Schema: `requirement-workflow/schemas/human-acceptance.schema.yaml`.

Gates: status recorded, findings have owner phase, upstream candidates recorded, product approved, customer delivery sanitized, delivery build/runtime verified where applicable, internal artifact leak check passed, `CUSTOMER_DELIVERY_READY`.

Policies: `VISUAL_QA_CHECKLIST.md`, `CANONICAL_TEMPLATE_ACCEPTANCE.md`.

Statuses: `APPROVED`, `APPROVED_WITH_NOTES`, `REJECTED`.

Failure classes: `HUMAN_ACCEPTANCE_REJECTED`, `PRODUCT_REALISM_GAP`, `MEDIA_SEMANTIC_MISMATCH`, `COPY_QUALITY_GAP`, `USABILITY_GAP`, `DELIVERY_INTERNAL_ARTIFACT_LEAK`, `DELIVERY_SECRET_FILE_PRESENT`, `DELIVERY_CANONICAL_TERMINOLOGY_LEAK`, `DELIVERY_RUNTIME_DEPENDENCY_MISSING`, `INVALID_DELIVERY_MANIFEST`.

Handoff: complete when approved, otherwise P7 Repair Loop with owner phase.

Delivery responsibility: distinguish product acceptance from delivery acceptance. P8 prepares or verifies sanitized customer delivery and excludes internal Canonical artifacts from the handoff copy.
