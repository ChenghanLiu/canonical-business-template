# Media Opportunity Matrix

Purpose: keep naturally visual entities visually rich even before final customer assets are available.

Core rule:

```text
VISUAL ENTITIES SHOULD HAVE MEDIA SURFACES EVEN WHEN FINAL ASSETS ARE NOT YET PROVIDED.
```

If real customer images are unavailable, use Golden Media placeholders, stable aspect ratios, and MediaAsset bindings. Do not remove the media layout.

## Matrix

| Entity / Page Surface | Visual Importance | Required Slot | Optional Slot | Aspect Ratio | Fallback | Upload Owner | UI Context | Requirement IDs | Status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `[coach/provider highlight]` | HIGH | `COACH/AVATAR` | `COACH/GALLERY` | 4:5 or 1:1 | Portrait placeholder | `[role]` | homepage/listing/profile |  |  |
| `[equipment/product]` | HIGH | `[ENTITY]/COVER` | `[ENTITY]/GALLERY` | 4:3 / 16:9 | Product placeholder | `[role]` | catalog/detail/admin |  |  |
| `[venue/destination]` | HIGH | `[ENTITY]/HERO` | `[ENTITY]/GALLERY` | 16:6 / 16:9 | Venue placeholder | `[role]` | homepage/info page |  |  |
| `[article/announcement]` | MEDIUM | `[ENTITY]/COVER` |  | 16:9 | Content placeholder | `[role]` | home/content detail |  |  |

## Media Richness Gate

Fail readiness if:

- visually important entity is rendered text-only without justification
- media slot defined in domain but ignored in customer-facing presentation
- lack of final assets caused image layouts to be removed
- placeholders are missing where media is expected

