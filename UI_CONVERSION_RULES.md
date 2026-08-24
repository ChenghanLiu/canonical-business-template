# UI Conversion Rules For Future AI Agents

Core principle: **Golden Master capabilities must not define customer-facing terminology or information architecture.**

The Golden Master provides reusable capabilities and mature UI primitives. The normalized customer specification defines what the customer should see and use.

Use **PRESERVE -> ADAPT -> EXTEND**, not Replace -> Redesign.

For controlled variation, use **REUSE -> COMPOSE -> VARY -> INVENT**.

Stable design grammar + variable product expression:

```text
Same quality.
Different product personality.
```

1. Do not redesign from scratch.
2. Select a UI profile before implementation.
3. Preserve the stable UX foundation.
4. Prefer existing variants.
5. Do not create one-off visual structures unless truly necessary.
6. Do not scatter colors or arbitrary styles through components.
7. Replace placeholders with customer media when supplied.
8. Do not embed random stock media dependencies.
9. Preserve media aspect ratios.
10. Preserve loading, error, and empty behavior.
11. Preserve responsive navigation.
12. Customer systems must look domain-specific rather than recolored clones.
13. Customer-facing generic template labels must be removed.
14. Never declare READY based only on build/test success.
15. Run visual QA in the actual browser before delivery.
16. Verify role journeys and permission-aware navigation.
17. Verify upload, delete, reorder, and persistence when media changes are part of the conversion.
18. Verify role-specific surfaces are hidden and blocked for unrelated roles across navigation, route, page, visible action, API, and business operation.
19. Enforce `NO CAPABILITY -> NO SURFACE`: do not leave `DEAD_SURFACE` buttons, tabs, forms, or links visible to roles that cannot complete the action.
20. Verify required workflows expose actions and state transitions, not just read-only lists.
21. Verify presentation is contextual by role/page/task instead of repeated raw cards.
22. Select `VITE_APP_LOCALE` before product QA and verify the localized build in the browser.
23. Use `term()` for domain nouns and `t()` for shared UI copy; do not hard-code customer-visible English into converted Vue surfaces.
24. Run `python3 requirement-workflow/tools/localization_scan.py <project>` and review every finding before acceptance.

## Protected Golden UI Defaults

Preserve and adapt these by default:

- global page width
- typography hierarchy
- spacing rhythm
- card language
- header system
- mega menu system
- responsive behavior
- Hero archetypes
- listing archetypes
- detail archetypes
- account-center archetypes
- dashboard archetypes
- media placeholders
- loading/empty/error states
- dialogs/drawers/forms
- tables
- media upload components

Replacing a protected archetype requires written justification in `productization/UI_ARCHETYPE_MAPPING.md`.

## Four UI Freedom Layers

| Layer | Scope | Freedom |
| --- | --- | --- |
| A. Design System Foundation | spacing, typography hierarchy, controls, forms, modals, states, accessibility, breakpoints, tables, uploader behavior | LOW |
| B. Component / Archetype Selection | homepage, listing, detail, account, dashboard choices | MEDIUM |
| C. Page Composition | sections, ordering, prominence, rhythm, media/card/information density | MEDIUM-HIGH |
| D. Brand / Domain Expression | palette, imagery, copy, terminology, ratios, whitespace personality, surface treatment | HIGH |

Variation must trace to domain characteristics, user mental model, media availability, task priority, `UI_PROFILE`, and `VISUAL_DIRECTION.md`. Do not change things randomly just to look different.

## Product IA Rules

- Do not derive navigation directly from backend entities.
- Do not create one navigation item per database table.
- Do not create navigation based on generic Golden Master modules.
- Navigation must reflect user tasks, be domain-specific, role-aware, and non-duplicative.
- If two destinations serve the same user goal, merge them, establish hierarchy, or rename them before implementation.
- Role-specific business transactions must not appear to unrelated roles.
- Public read access must not imply transaction action access.
- ADMIN must not be treated as an automatic business-role superset.

## Homepage Rules

Public/customer homepages normally prioritize brand/product identity, primary value proposition, major user actions, services/categories, featured content, announcements/events, trust/context, and support.

Use the Golden Master Hero architecture whenever appropriate. For visually rich domains, keep a strong media-backed Hero. If imagery is unavailable, keep the image area and use the Golden UI media placeholder.

Do not turn public homepages into operational dashboards unless the requirement explicitly calls for it.

Operational KPIs normally inappropriate for anonymous users:

- total database equipment count
- rental order count
- revenue
- number of bookings
- internal inventory metrics
- staff workload

## CTA Rules

Every major CTA must describe the result of clicking it.

Bad: `Explore`, `Open`, `Browse`, `Manage`, `Go`

Better: domain-specific action labels.

Do not create duplicate primary actions in the same viewport without documented UX justification. Header Login plus Hero Login normally fails Product QA.

## Contextual Presentation Rules

Data must be composed into product experiences, not merely rendered. Avoid generic `v-for` pages that print raw fields into identical large cards.

The same entity should change presentation by context:

- homepage: promotional/media-rich card
- booking/purchase flow: availability/service card
- account center: compact activity/history row
- operational workspace: queue/table/actionable list
- admin: management table or executive dashboard panel

Operational workspaces must help the user do work with queues, status filters, pending states, and inline actions. Account centers should be scan-friendly and grouped.

## Media Opportunity Rules

Visual entities such as products, equipment, coaches/providers, venues, destinations, events, articles, pets, and properties should keep cover/avatar/gallery/hero/thumbnail surfaces. If real assets are not supplied, preserve the layout with Golden Media placeholders and stable aspect ratios.

## Template Abstraction Containment

Forbidden in customer-facing UI unless explicitly appropriate to the customer's domain:

- Resource, Resources, Resource Media
- Generic Operations
- Workflow Entry Point
- Configurable
- Persisted Resource
- MediaAsset
- CRUD
- RBAC
- API
- MySQL
- JPA
- Flyway
- Database Record
- Backend
- Frontend
- real persisted data

These terms are allowed in source code, architecture docs, developer docs, acceptance reports, and the Golden Master template itself.

## Ready Failure Conditions

A converted system is NOT ready if any are true:

- Golden Master generic terminology leaks into customer UI.
- Generic Golden Master seed records remain.
- Developer-facing implementation prose appears in customer pages.
- Public homepage resembles an admin dashboard without requirement justification.
- Primary navigation contains ambiguous duplicates.
- Major CTA labels are unclear.
- Duplicate Login/primary actions exist without intentional reason.
- Customer must understand Golden Master abstractions to use the system.
- A visually strong Golden UI archetype was replaced with an inferior layout without justification.
- Required image/media areas were removed merely because real customer images are unavailable.
- Only build/API/Docker tests were performed without visual/product QA.
- Role-specific modules or CTAs are visible to unrelated roles.
- ADMIN is treated as an automatic business-role superuser for member/provider/service transactions.
- Required role workflows are read-only lists without required actions.
- Workflow transitions do not propagate to affected roles.
- Pages are raw record dumps or giant repeated generic cards.
- Operational workspaces are passive history pages.
- Naturally visual entities are text-only without justification.
- Converted UI is only a recolored/renamed Golden Master clone.
- Variation is arbitrary and weakens design.
- Customer-specific visual direction or page composition is missing.
- Golden UI quality floor is violated.
