# Requirement Compiler v1

Requirement Compiler v1 turns raw customer requirements into a normalized specification package before any implementation work begins.

Version v1.1 adds a demo-first Default Decision Policy so safe demo/showcase assumptions do not become unnecessary implementation blockers.

Version v1.2 adds a mandatory Productization / UI Adaptation phase between normalized requirements and implementation. A system that is functionally correct but still feels like a renamed template is a failed conversion.

Version v1.3 adds Architecture Preservation and Controlled Variation gates. A functional conversion that collapses clean code organization or produces either random weak UI or a recolored clone is a failed conversion.

Version v1.4 adds Role Surface Isolation, Workflow Action Completeness, Contextual Presentation, Media Opportunity, and Feature Completeness gates. A conversion that lets unrelated roles use role-specific actions, treats ADMIN as a business-role superset, implements read-only fake workflows, or dumps raw data into generic cards is a failed conversion.

This workflow is documentation/tooling only. It must not change Java entities, Vue pages, migrations, Docker configuration, or business behavior during the compiler stage.

## Core Rule

Separate every statement into one of four statuses:

| Status | Meaning |
| --- | --- |
| `REQUIRED` | Direct customer fact or unavoidable requirement from the source material. |
| `ASSUMED` | Implementation assumption made to complete the spec; must be visible and reviewable. |
| `ASSUMED_BY_POLICY` | Ambiguity safely resolved by `DEFAULT_DECISION_POLICY.md`. |
| `OPTIONAL` | Nice-to-have or explicitly non-mandatory requirement. |
| `UNRESOLVED` | Missing, ambiguous, or contradictory requirement that must not be silently decided. |
| `HUMAN_DECISION_REQUIRED` | A material unresolved decision blocks implementation readiness. |
| `IMPLEMENTATION_DEVIATION_BY_POLICY` | A soft technical preference is documented but Golden Master capability is used. |

Conflicting requirements are marked `CONFLICT` and kept visible until resolved.

## Compiler Outputs

Canonical normalized documents:

- `CUSTOMER_SPEC.md`
- `DOMAIN_SPEC.md`
- `ROLE_PERMISSION_MATRIX.md`
- `ROLE_SURFACE_MATRIX.md`
- `ROLE_ACTION_MATRIX.md`
- `WORKFLOW_SPEC.md`
- `UI_PROFILE.md`
- `PAGE_MAP.md`
- `ACCEPTANCE_TESTS.md`

Additional implementation-readiness documents:

- `TEMPLATE_FIT_REPORT.md`
- `MODULE_SELECTION.md`
- `SPEC_VALIDATION_CHECKLIST.md`
- `customer-spec.yaml`

Mandatory productization documents, created after normalized requirements and before frontend implementation:

- `productization/PRODUCT_INFORMATION_ARCHITECTURE.md`
- `productization/USER_MENTAL_MODEL.md`
- `productization/DOMAIN_TERMINOLOGY_MAP.md`
- `productization/NAVIGATION_SPEC.md`
- `productization/HOMEPAGE_SPEC.md`
- `productization/PAGE_PURPOSE_MATRIX.md`
- `productization/CONTEXTUAL_PRESENTATION_MAP.md`
- `productization/MEDIA_OPPORTUNITY_MATRIX.md`
- `productization/UI_ARCHETYPE_MAPPING.md`
- `productization/VISUAL_DIRECTION.md`
- `productization/PAGE_COMPOSITION_SPEC.md`
- `productization/PRODUCT_COPY_RULES.md`
- `productization/PRODUCTIZATION_CHECKLIST.md`
- `productization/PRODUCT_ACCEPTANCE_TESTS.md`
- `productization/CUSTOMER_FACING_SCAN.md`
- `productization/UI_VARIATION_REVIEW.md`
- `productization/FEATURE_COMPLETENESS_REPORT.md`

Mandatory architecture conversion document, created during implementation planning and completed before readiness:

- `ARCHITECTURE_CONVERSION_REPORT.md`

Reusable instructions:

- `REQUIREMENT_COMPILER_PROMPT.md`
- `CONVERSION_AGENT_PROMPT.md`
- `ARCHITECTURE_PRESERVATION_RULES.md`
- `AUTOMATION_PREPARATION.md`
- `DEFAULT_DECISION_POLICY.md`
- `default-decision-policy.yaml`
- `templates/`
- `examples/`

## Recommended Package Shape

```text
customer-spec/
  source/
    raw-requirements.md
  normalized/
    CUSTOMER_SPEC.md
    DOMAIN_SPEC.md
    ROLE_PERMISSION_MATRIX.md
    ROLE_SURFACE_MATRIX.md
    ROLE_ACTION_MATRIX.md
    WORKFLOW_SPEC.md
    UI_PROFILE.md
    PAGE_MAP.md
    ACCEPTANCE_TESTS.md
    TEMPLATE_FIT_REPORT.md
    MODULE_SELECTION.md
    SPEC_VALIDATION_CHECKLIST.md
    customer-spec.yaml
    productization/
      PRODUCT_INFORMATION_ARCHITECTURE.md
      USER_MENTAL_MODEL.md
      DOMAIN_TERMINOLOGY_MAP.md
      NAVIGATION_SPEC.md
      HOMEPAGE_SPEC.md
      PAGE_PURPOSE_MATRIX.md
      CONTEXTUAL_PRESENTATION_MAP.md
      MEDIA_OPPORTUNITY_MATRIX.md
      UI_ARCHETYPE_MAPPING.md
      VISUAL_DIRECTION.md
      PAGE_COMPOSITION_SPEC.md
      PRODUCT_COPY_RULES.md
      PRODUCTIZATION_CHECKLIST.md
      PRODUCT_ACCEPTANCE_TESTS.md
      CUSTOMER_FACING_SCAN.md
      UI_VARIATION_REVIEW.md
      FEATURE_COMPLETENESS_REPORT.md
    ARCHITECTURE_CONVERSION_REPORT.md
```

## Golden Master References

The compiler must read these before selecting UI variants:

- `UI_SYSTEM.md`
- `UI_VARIANTS.md`
- `UI_CONVERSION_RULES.md`

The Conversion Agent must also read:

- `requirement-workflow/ARCHITECTURE_PRESERVATION_RULES.md`
- `requirement-workflow/templates/productization/README.md`
- every template in `requirement-workflow/templates/productization/`

The compiler should also inspect reusable module documentation when available:

- `TEMPLATE_GUIDE.md`
- `TEMPLATE_INVENTORY.md`
- `GOLDEN_MASTER_FEATURE_MATRIX.md`
- `GOLDEN_MASTER_ROLE_JOURNEYS.md`
- `MEDIA_GUIDE.md`

## Default Decision Policy

Unless explicitly overridden, generated systems are `DEMO_SHOWCASE` systems. The compiler should consult `DEFAULT_DECISION_POLICY.md` after extracting explicit requirements and before escalating ambiguity to a human decision.

Default modes include:

- `paymentMode: DEMO_INTERNAL_WALLET`
- `credentialMode: DISPLAY_ONLY_CREDENTIAL`
- `storageMode: LOCAL_DOCKER_PERSISTENT_UPLOAD`
- `notificationMode: IN_APP_NOTIFICATION_OR_STATUS`
- `authMode: GOLDEN_MASTER_AUTH`
- `deploymentMode: LOCAL_DOCKER_COMPOSE`

Decision precedence:

```text
Explicit Customer Requirement
        ↓
Explicit Project Override
        ↓
Default Decision Policy
        ↓
Golden Master Existing Capability
        ↓
Simple Safe Assumption
        ↓
Human Decision Required
```

For normal demo/customer systems, aim for `0-3` genuinely necessary human decisions. Do not hide ambiguity; resolve safe ambiguity with policy and mark it `ASSUMED_BY_POLICY`.

## Readiness Gate

The normalized package is `READY FOR IMPLEMENTATION` only when:

- all required documents exist
- each requirement has traceability
- roles, entities, workflows, pages, permissions, UI profile, module selection, and acceptance tests are complete enough to implement
- assumptions and unresolved items are explicitly listed
- conflicts are documented instead of silently resolved

If the checklist fails, the package is `NOT READY FOR IMPLEMENTATION`.

Minor demo integration details should not fail readiness when the Default Decision Policy provides a safe decision. Reserve `NOT READY FOR IMPLEMENTATION` for unresolved choices that materially affect the domain model, ownership, workflows, database architecture, mandatory technology, or customer-visible behavior.

## Productization Gate

`READY FOR IMPLEMENTATION` means the normalized requirements are implementable. It does not mean frontend conversion may begin.

Before frontend implementation, the Conversion Agent must create and validate the `productization/` package. Productization is `PASS` only when:

- customer-facing information architecture is task-oriented
- user mental models are defined by role
- domain terminology replaces Golden Master abstractions
- navigation is domain-specific, role-aware, and non-duplicative
- homepage purpose, first viewport, CTA labels, and media strategy are specified
- every major page maps to a Golden UI archetype or justifies a new component
- visual direction, variation budget, and page composition are specified
- forbidden customer-facing copy is listed for scan
- architecture preservation plan exists for customer-specific packages/modules
- Product Acceptance Tests are ready for post-functional QA
- role surface isolation is documented across navigation, route, page, visible action, API, and business operation
- role/action/entity triples and workflow actions are complete
- contextual presentation is defined by entity + role + page purpose + user task
- visual entities have media opportunities, placeholders, and binding expectations
- feature completeness is judged by business outcome, not merely route/page/API existence

Stop implementation if major IA, terminology, navigation, homepage, role surface, action completeness, presentation, media, or archetype conflicts remain.

## Conversion Agent Phase Sequence

Future Conversion Agents must follow this order:

1. Read normalized requirement package.
2. Read Golden Master capability/UI documentation.
3. Extract role/action/entity contracts.
4. Create `ROLE_SURFACE_MATRIX.md`, `ROLE_ACTION_MATRIX.md`, and feature depth notes.
5. Create product mental model, information architecture, and terminology map.
6. Create visual direction, page composition, archetype selection, contextual presentation map, media opportunity matrix, and feature completeness report.
7. Create architecture conversion plan.
8. Run Productization Validation. Stop if major conflicts remain.
9. Copy Golden Master.
10. Preserve reusable infrastructure structure.
11. Implement customer-specific feature packages.
12. Implement role-specific surfaces/actions.
13. Disable superseded generic customer surfaces and unrelated role surfaces.
14. Convert frontend using `REUSE -> COMPOSE -> VARY -> INVENT`.
15. Run Functional QA.
16. Run Role Surface Isolation QA.
17. Run Workflow Action Completeness QA.
18. Run Architecture Preservation QA.
19. Run Product QA.
20. Run Contextual Presentation + Media Richness QA.
21. Run Controlled Variation QA.
22. Run Visual QA.
23. Only then declare ready for human acceptance.

## Role Surface Isolation Gate

Fail if unrelated roles see business-role-specific navigation, can open role-specific pages by URL, see role-specific CTAs, execute APIs for the wrong business actor, or if UI route permissions and backend business-operation permissions disagree.

ADMIN is not automatically a business-role superset. ADMIN may manage, inspect, configure, and audit unless explicitly granted a business workflow actor role.

## Workflow Action Completeness Gate

Fail if a required role can only view but not act, a workflow does not reach the required outcome, state transitions exist only in backend without UI controls, UI controls do not persist state transitions, cross-role propagation is unverified, or action permissions do not match `ROLE_ACTION_MATRIX.md`.

## Contextual Presentation + Media Richness Gate

Fail if pages default to raw repeated cards, the same entity presentation is reused everywhere without context, account centers behave like raw record dumps, operational workspaces are passive history pages, naturally visual entities are text-only without justification, or media slots/placeholders are ignored.

## Architecture Preservation Gate

Before readiness, `ARCHITECTURE_CONVERSION_REPORT.md` must show:

- Golden Master packages reused unchanged
- packages extended
- new customer packages
- packages disabled
- files moved
- layer-boundary deviations
- monolithic files introduced
- justification for exceptions

Fail if customer backend/frontend code collapses into monolithic layer-mixed files, reusable infrastructure and customer domain become tangled, disabled generic modules remain exposed, or feature ownership becomes unclear.

## Controlled Variation Gate

Controlled variation follows:

```text
REUSE -> COMPOSE -> VARY -> INVENT
```

Fail if the converted UI is only a recolored/renamed Golden Master clone, variation is arbitrary and weakens design, customer-specific visual direction is missing, all major page compositions remain identical without justification, or the Golden UI quality floor is violated.
