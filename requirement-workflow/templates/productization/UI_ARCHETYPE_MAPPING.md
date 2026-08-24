# UI Archetype Mapping

Purpose: preserve Golden UI quality by mapping every major page to an existing archetype before coding.

Rule: **Preserve -> Adapt -> Extend**, not Replace -> Redesign.

Controlled variation sequence: **REUSE -> COMPOSE -> VARY -> INVENT**.

## Protected Golden UI Defaults

Conversion agents should preserve and adapt:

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

## Mapping Table

| Customer page | Route | Golden UI archetype | Variation status | Adaptations required | New component needed? | Justification if new |
| --- | --- | --- | --- | --- | --- | --- |
| Homepage | `/` | Hero Homepage Archetype | ADAPTED / SIGNIFICANTLY_VARIED / SAME_BY_DESIGN | Domain copy, CTA, media, featured cards | No |  |
| `[page]` | `[route]` | `[archetype]` |  | `[adaptations]` | `[yes/no]` | `[required if yes]` |

## Invention Rule

Inventing a new major UI archetype is allowed only when reuse, composition, and controlled variation cannot satisfy the normalized requirement. Document the failed alternatives and validation plan.

## Validation

- [ ] Every major page maps to an archetype.
- [ ] New layouts/components have written justification.
- [ ] A strong Golden archetype was not replaced with a weaker layout.
- [ ] Media placeholders remain when real customer imagery is unavailable.
- [ ] Visual quality is reviewed against Golden Master screenshots/behavior.
- [ ] Variation choices are traceable to `VISUAL_DIRECTION.md`.
- [ ] Clone risk is reviewed in `UI_VARIATION_REVIEW.md`.
