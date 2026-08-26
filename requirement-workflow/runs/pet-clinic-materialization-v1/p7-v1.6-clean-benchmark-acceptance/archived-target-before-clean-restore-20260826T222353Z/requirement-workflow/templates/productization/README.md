# Productization / UI Adaptation Phase

This package is mandatory after normalized requirements are marked `READY FOR IMPLEMENTATION` and before frontend implementation begins.

Core principle:

**Golden Master capabilities must not define customer-facing terminology or information architecture.**

The Golden Master answers: "What reusable capabilities and UI primitives already exist?"

The normalized customer specification answers: "What product should the customer actually see and use?"

Internal mappings are allowed. Customer-facing UI must use the customer's domain language, task structure, and mental model.

## Required Artifacts

Create these files in each conversion package under `productization/`:

- `PRODUCT_INFORMATION_ARCHITECTURE.md`
- `USER_MENTAL_MODEL.md`
- `DOMAIN_TERMINOLOGY_MAP.md`
- `NAVIGATION_SPEC.md`
- `HOMEPAGE_SPEC.md`
- `PAGE_PURPOSE_MATRIX.md`
- `CONTEXTUAL_PRESENTATION_MAP.md`
- `MEDIA_OPPORTUNITY_MATRIX.md`
- `UI_ARCHETYPE_MAPPING.md`
- `VISUAL_DIRECTION.md`
- `PAGE_COMPOSITION_SPEC.md`
- `PRODUCT_COPY_RULES.md`
- `PRODUCTIZATION_CHECKLIST.md`
- `PRODUCT_ACCEPTANCE_TESTS.md`
- `UI_VARIATION_REVIEW.md`
- `FEATURE_COMPLETENESS_REPORT.md`

Supporting validation artifact:

- `CUSTOMER_FACING_SCAN.md`

## Mandatory Sequence

```text
NORMALIZED REQUIREMENTS
        ↓
ROLE SURFACE + ACTION MATRICES
        ↓
PRODUCTIZATION / UI ADAPTATION
        ↓
ARCHITECTURE CONVERSION PLAN
        ↓
IMPLEMENTATION PLAN
        ↓
CONVERSION
        ↓
FUNCTIONAL QA
        ↓
ROLE SURFACE ISOLATION QA
        ↓
WORKFLOW ACTION COMPLETENESS QA
        ↓
ARCHITECTURE PRESERVATION QA
        ↓
PRODUCT QA
        ↓
CONTEXTUAL PRESENTATION + MEDIA RICHNESS QA
        ↓
CONTROLLED VARIATION QA
        ↓
VISUAL QA
```

## Preserve -> Adapt -> Extend

1. Preserve mature Golden UI structure and primitives wherever they fit.
2. Adapt terminology, copy, images/media, domain fields, CTA labels, navigation, content hierarchy, feature cards, and user journeys.
3. Extend only when the normalized requirement cannot reasonably be expressed through existing Golden UI archetypes.

Do not replace a strong Golden UI archetype with a weaker custom layout without a written justification in `UI_ARCHETYPE_MAPPING.md`.

## Stable Design Grammar + Variable Product Expression

The Golden UI should be treated as design grammar, interaction foundation, component system, archetype library, composition system, and variation system.

Goal:

```text
Same quality.
Different product personality.
```

Use:

```text
REUSE -> COMPOSE -> VARY -> INVENT
```

Do not make systems different randomly. Controlled variation must trace to domain characteristics, user mental model, media availability, task priority, `UI_PROFILE`, and `VISUAL_DIRECTION.md`.

## Blocking Rule

Stop implementation if productization validation still contains unresolved major conflicts in:

- information architecture
- terminology
- navigation overlap
- homepage purpose
- role-specific experience
- role surface isolation
- role/action/entity completeness
- Golden UI archetype mapping
- missing visual direction or composition spec
- missing contextual presentation map
- missing media opportunity matrix
- uncontrolled clone/rewrite risk
- forbidden customer-facing copy

Productization validation must include a customer-facing scan for generic template terminology, developer copy, generic seed data, duplicate primary actions, and navigation overlap.
