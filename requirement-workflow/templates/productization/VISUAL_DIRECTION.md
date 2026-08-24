# Visual Direction

Purpose: define controlled, domain-specific visual variation before frontend implementation.

Core principle:

**Stable design grammar + variable product expression.**

The Golden UI is not a single fixed skin. It is a design grammar, interaction foundation, component system, archetype library, composition system, and variation system.

Goal:

```text
Same quality.
Different product personality.
```

## Direction Summary

| Dimension | Decision | Rationale |
| --- | --- | --- |
| Visual personality |  |  |
| Media intensity | LOW / MEDIUM / HIGH |  |
| Information density | LOW / MEDIUM / HIGH |  |
| Card density | LOW / MEDIUM / HIGH |  |
| Typography personality | neutral / structured / bold / editorial / other |  |
| Whitespace level | compact / medium / generous |  |
| Hero style |  |  |
| Navigation personality |  |  |
| Primary visual hierarchy | Media > Typography > Cards / Information > Actions > Media / other |  |
| Brand tone |  |  |
| Allowed archetype variation |  |  |
| Golden UI preservation level | strict / balanced / expressive |  |

## Four UI Freedom Layers

| Layer | Scope | Freedom target | Conversion rule |
| --- | --- | --- | --- |
| A. Design System Foundation | spacing, typography hierarchy, buttons, forms, modals/drawers, loading/empty/error, status badges, accessibility basics, breakpoints, tables, media uploader behavior | LOW | Preserve |
| B. Component / Archetype Selection | homepage, listing, detail, account, dashboard archetype choices | MEDIUM | Select from taxonomy |
| C. Page Composition | sections, ordering, prominence, rhythm, media/card/information density | MEDIUM-HIGH | Compose for domain/user goals |
| D. Brand / Domain Expression | palette, imagery, hero media, visual personality, copywriting, domain terminology, image ratios, whitespace personality, subtle surface treatment | HIGH | Vary through tokens/config and traceable decisions |

## Variation Budget

Each conversion should intentionally vary at least 3-5 meaningful dimensions while keeping core UX stable.

Candidate dimensions:

- Hero archetype
- Home section composition
- Brand preset/tokens
- Media intensity
- Listing archetype
- Detail archetype
- Navigation grouping
- Information density
- Typography emphasis
- Card image ratio

Do not satisfy variation only by changing the primary color.

## Brand Preset Adaptation

Existing presets are starting points, not fixed products.

| Base preset | Customer adaptation | Token/config changes | Rationale |
| --- | --- | --- | --- |
|  |  |  |  |

Do not create scattered one-off CSS. Customer brand adjustments should remain token/config driven.

## Randomness Ban

Do not make changes merely to "look different." Every significant visual choice must trace to:

- domain characteristics
- user mental model
- media availability
- task priority
- `UI_PROFILE`
- this `VISUAL_DIRECTION`

## Validation

- [ ] Visual choices are traceable to domain/user/task needs.
- [ ] At least 3-5 variation-budget dimensions are intentionally selected or justified as stable.
- [ ] Variation does not weaken Golden UI quality.
- [ ] Brand adjustments are token/config driven.
- [ ] Required media slots remain even when real assets are unavailable.
