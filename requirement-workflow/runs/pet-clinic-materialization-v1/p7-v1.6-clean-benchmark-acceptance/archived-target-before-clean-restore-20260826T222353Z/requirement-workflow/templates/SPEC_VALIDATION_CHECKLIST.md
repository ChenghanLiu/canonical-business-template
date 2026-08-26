# SPEC_VALIDATION_CHECKLIST

Mark the package `READY FOR IMPLEMENTATION` only when every blocking item passes or is explicitly accepted.

This checklist validates normalized requirement readiness. It does not replace the mandatory Productization / UI Adaptation phase. A package can be `READY FOR IMPLEMENTATION` while still requiring productization before frontend coding.

## Required Documents

| Document | Present? | Pass? | Notes |
| --- | --- | --- | --- |
| CUSTOMER_SPEC.md |  |  |  |
| DOMAIN_SPEC.md |  |  |  |
| ROLE_PERMISSION_MATRIX.md |  |  |  |
| ROLE_SURFACE_MATRIX.md |  |  |  |
| ROLE_ACTION_MATRIX.md |  |  |  |
| WORKFLOW_SPEC.md |  |  |  |
| UI_PROFILE.md |  |  |  |
| PAGE_MAP.md |  |  |  |
| ACCEPTANCE_TESTS.md |  |  |  |
| TEMPLATE_FIT_REPORT.md |  |  |  |
| MODULE_SELECTION.md |  |  |  |
| customer-spec.yaml |  |  |  |

## Required Next-Phase Productization Documents

These may be created after this checklist passes, but must exist before frontend implementation:

| Document | Present? | Pass? | Notes |
| --- | --- | --- | --- |
| productization/PRODUCT_INFORMATION_ARCHITECTURE.md |  |  |  |
| productization/USER_MENTAL_MODEL.md |  |  |  |
| productization/DOMAIN_TERMINOLOGY_MAP.md |  |  |  |
| productization/NAVIGATION_SPEC.md |  |  |  |
| productization/HOMEPAGE_SPEC.md |  |  |  |
| productization/PAGE_PURPOSE_MATRIX.md |  |  |  |
| productization/CONTEXTUAL_PRESENTATION_MAP.md |  |  |  |
| productization/MEDIA_OPPORTUNITY_MATRIX.md |  |  |  |
| productization/UI_ARCHETYPE_MAPPING.md |  |  |  |
| productization/VISUAL_DIRECTION.md |  |  |  |
| productization/PAGE_COMPOSITION_SPEC.md |  |  |  |
| productization/PRODUCT_COPY_RULES.md |  |  |  |
| productization/PRODUCTIZATION_CHECKLIST.md |  |  |  |
| productization/PRODUCT_ACCEPTANCE_TESTS.md |  |  |  |
| productization/CUSTOMER_FACING_SCAN.md |  |  |  |
| productization/UI_VARIATION_REVIEW.md |  |  |  |
| productization/FEATURE_COMPLETENESS_REPORT.md |  |  |  |
| ARCHITECTURE_CONVERSION_REPORT.md |  |  |  |

## Validation Gate

| Check | Pass? | Blocking? | Notes |
| --- | --- | --- | --- |
| Every role is defined |  | yes |  |
| Every page has role access |  | yes |  |
| Role surface matrix distinguishes public read from transactions |  | yes |  |
| Six-layer role isolation is specified for role-specific workflows |  | yes |  |
| ADMIN is not treated as automatic business-role superset |  | yes |  |
| Role/action/entity triples are extracted |  | yes |  |
| Role action matrix includes required mutations and transitions |  | yes |  |
| Every domain entity is defined |  | yes |  |
| Every relationship is defined or explicitly unresolved |  | yes |  |
| Important workflows have state transitions |  | yes |  |
| Important workflows have action-state contracts |  | yes |  |
| Cross-role workflow effects are identified |  | yes |  |
| Permissions match role responsibilities |  | yes |  |
| Unresolved items are explicitly marked |  | yes |  |
| Conflicts are explicitly marked |  | yes |  |
| Terminology aliases are normalized |  | yes |  |
| UI profile uses existing variants or marks `NEW_VARIANT_REQUIRED` |  | yes |  |
| Productization phase is scheduled before frontend implementation |  | yes |  |
| Architecture Preservation Gate is scheduled before final readiness |  | yes |  |
| Controlled Variation Gate is scheduled before final readiness |  | yes |  |
| Module selection exists |  | yes |  |
| Critical requirements have acceptance scenarios |  | yes |  |
| Acceptance scenarios include cross-role action propagation where applicable |  | yes |  |
| Acceptance scenarios include negative role-isolation cases |  | yes |  |
| Assumptions are not represented as customer facts |  | yes |  |
| Policy-resolved assumptions are marked `ASSUMED_BY_POLICY` |  | yes |  |
| Human decisions are limited to material blockers |  | yes | Target 0-3 for normal demo systems. |
| Media needs are mapped to entities and pages |  | no |  |
| Naturally visual entities have media opportunities or explicit no-media justification |  | yes |  |
| Docker persistence expectations are stated |  | yes |  |

## Final Decision

| Decision | Value |
| --- | --- |
| Implementation readiness | `NOT READY FOR IMPLEMENTATION` |
| Blocking unresolved items |  |
| Blocking conflicts |  |
| Human decision count |  |
| Reviewer |  |
| Date |  |

## Productization Handoff

| Field | Value |
| --- | --- |
| Productization required before frontend implementation | yes |
| Productization template source | `requirement-workflow/templates/productization/` |
| Productization may be skipped? | no |
| Architecture report required before readiness | yes |
| Controlled variation review required before readiness | yes |
| Role surface isolation QA required before readiness | yes |
| Workflow action completeness QA required before readiness | yes |
| Contextual presentation and media richness QA required before readiness | yes |
