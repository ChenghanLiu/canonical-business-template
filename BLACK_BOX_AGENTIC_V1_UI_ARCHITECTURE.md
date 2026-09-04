# Black-Box Agentic V1 UI Architecture

## Principle

Reuse the Canonical UI work as a design system and quality foundation, not as a fixed page template.

```text
Shared quality language.
Variable product composition.
Domain-appropriate experience.
```

## Reusable Foundation

Existing assets to preserve:

- `UI_DNA.md`
- `UI_SYSTEM.md`
- `UI_CONVERSION_RULES.md`
- `VISUAL_QA_CHECKLIST.md`
- `config/ui-dna.yaml`
- `frontend/src/config/uiDna.ts`
- `frontend/src/styles.css`
- `frontend/src/components/ui/*`

The foundation defines:

- typography hierarchy
- spacing scale
- color and semantic color discipline
- button hierarchy
- forms and drawers
- tables and data density
- cards with restrained quality
- modals and confirmations
- badges and statuses
- loading, empty, and error states
- responsive navigation
- media placeholders and upload controls
- accessibility basics

## UI Design Brief

Before coding, produce a lightweight UI Design Brief derived from the domain and requirements.

Suggested fields:

```yaml
schemaVersion: 1
domain: string
audience: string
visualDirection: string
navigationModel: STANDARD_HEADER | WORKSPACE_NAV | PORTAL_NAV | QUEUE_NAV
informationDensity: compact | balanced | editorial
primaryWorkspacePattern: string
homepageComposition: string
dashboardStrategy: string
interactionStyle: string
mediaIntensity: low | medium | high
localization: string
accessibilityPriorities: []
compositionFingerprint:
  navigationType: string
  homepageType: string
  heroType: string
  primaryWorkspaceType: string
  kpiArrangement: string
  tableProminence: string
  chartProminence: string
  detailInteraction: string
  layoutDensity: string
```

## Composition Diversity

The framework should allow different product structures, such as:

- Operations Command Center
- Analytical Dashboard
- Workflow Console
- Resource Management Workspace
- Portal
- Timeline Workspace
- Queue + Context Workspace
- Calendar/Scheduling Workspace
- Inventory Workspace

Do not require every generated app to use the same sidebar, hero, KPI strip, chart grid, or table layout.

## Visual QA Layer

Visual QA should combine deterministic checks and subjective review.

Deterministic checks:

- page loads
- no critical console errors
- no unexpected required-network failures
- no horizontal overflow
- no major overlap or clipping
- key controls have accessible names
- required media slots render or show stable placeholders
- responsive breakpoints work
- localized text fits

AI or human-assisted review:

- visual polish
- hierarchy
- domain appropriateness
- information density
- interaction completeness
- template-clone similarity

## Template-Clone Prevention

Shared components are acceptable. Repeated page composition across unrelated domains is not.

Future lightweight fingerprint dimensions:

- navigationType
- homepageType
- heroPresence/type
- primaryWorkspaceType
- KPI arrangement
- table prominence
- chart prominence
- detail interaction
- layout density

This is not pixel matching and not a complex similarity engine. It is a review aid that flags unjustified sameness.

## Visual QA Example

Two unrelated domains can share the same design foundation:

Clinic appointment system:

- calendar/timeline workspace
- patient context panel
- compact operational density
- muted clinical palette
- appointment status badges
- homepage focused on booking and care access

Kitchen production planner:

- production board
- capacity and exception queues
- inventory alerts
- higher-density operations console
- warmer service palette
- dashboard focused on demand, prep, and bottlenecks

They may share buttons, tables, forms, status badges, spacing rules, and accessibility standards. They should not share the same homepage structure, KPI placement, navigation emphasis, or primary workspace composition unless the domain reason is explicit.

## UI Repair

UI_QUALITY findings can route to Codex repair, but repair must not alter business semantics merely to satisfy visual checks. Visual repair evidence should include screenshots, DOM/geometry data, console/network data, and affected requirement IDs where relevant.

## UI Quality Contract

Final UI acceptance requires:

- Visual Quality = PASS
- Information Hierarchy = PASS
- Layout Integrity = PASS
- Responsive Quality = PASS
- Localization = PASS
- Interaction Completeness = PASS
- Domain Appropriateness = PASS
- Template Clone Similarity = PASS or JUSTIFIED

