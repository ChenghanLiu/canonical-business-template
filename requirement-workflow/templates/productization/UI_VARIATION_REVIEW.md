# UI Variation Review

Purpose: compare the converted project against the Golden Master and confirm controlled variation.

The Golden Master is the minimum visual-quality floor, not the required final appearance. A converted page may look different. It must not look visibly less considered.

## Review Status Values

| Status | Meaning |
| --- | --- |
| `SAME_BY_DESIGN` | Stable UX intentionally matches the Golden Master. |
| `ADAPTED` | Golden archetype preserved and domain/copy/media/composition adapted. |
| `SIGNIFICANTLY_VARIED` | Domain warrants a stronger composition/brand/archetype variation. |
| `UNJUSTIFIED_CLONE` | Only recolored/renamed with no domain reason. Fails QA. |
| `UNJUSTIFIED_REDESIGN` | Replaced a Golden archetype with weaker or arbitrary layout. Fails QA. |

Ideal result:

- some `SAME_BY_DESIGN` for stable UX
- many `ADAPTED`
- some `SIGNIFICANTLY_VARIED` where domain warrants
- zero `UNJUSTIFIED_CLONE`
- zero `UNJUSTIFIED_REDESIGN`

## Comparison Table

| Surface | Golden Master baseline | Converted result | Review status | Evidence | Required action |
| --- | --- | --- | --- | --- | --- |
| Homepage |  |  | SAME_BY_DESIGN / ADAPTED / SIGNIFICANTLY_VARIED / UNJUSTIFIED_CLONE / UNJUSTIFIED_REDESIGN |  |  |
| Listing |  |  |  |  |  |
| Detail |  |  |  |  |  |
| Account |  |  |  |  |  |
| Admin/staff dashboard |  |  |  |  |  |

## Clone Detection

Ask:

> Does this converted customer system look like the Golden Master with renamed text and recolored buttons?

If yes, fail Controlled Variation QA.

Indicators:

- identical homepage section order without domain reason
- identical CTA placement and wording pattern
- identical listing composition
- identical visual hierarchy
- only color/name changes
- same demo content structure

Do not force artificial variation where the existing archetype is genuinely the best fit. Variation should be domain-driven, not random.

## Controlled Variation Gate

Fail if:

- converted UI is only a recolored/renamed Golden Master clone
- variation is arbitrary and weakens design
- customer-specific visual direction is missing
- all major page compositions remain identical without justification
- Golden UI quality floor is violated

## Validation

- [ ] Review completed for homepage, listing, detail, account, and admin/staff dashboard.
- [ ] No `UNJUSTIFIED_CLONE`.
- [ ] No `UNJUSTIFIED_REDESIGN`.
- [ ] Variation choices trace to `VISUAL_DIRECTION.md`, `PAGE_COMPOSITION_SPEC.md`, user mental model, and normalized requirements.
