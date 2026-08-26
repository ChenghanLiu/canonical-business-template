# UI_PROFILE

The UI profile must use existing Golden UI variants unless no variant fits.

Read before completing this file:

- `UI_SYSTEM.md`
- `UI_VARIANTS.md`
- `UI_CONVERSION_RULES.md`
- `VISUAL_QA_CHECKLIST.md`
- `requirement-workflow/templates/productization/README.md`

## Selected Profile

| Setting | Selected Value | Existing Variant? | Reason | Requirement IDs | Status |
| --- | --- | --- | --- | --- | --- |
| brandPreset |  | yes |  |  |  |
| navigationVariant | `mega_overlay` | yes | Default Golden Master navigation. |  | ASSUMED |
| homeVariant |  | yes |  |  |  |
| listingVariant |  | yes |  |  |  |
| detailVariant |  | yes |  |  |  |
| userCenterVariant |  | yes |  |  |  |
| dashboardVariant |  | yes |  |  |  |
| adminDensity |  | yes |  |  |  |

If a setting cannot use an existing variant, set selected value to `NEW_VARIANT_REQUIRED` and explain why.

## Golden UI Preservation Decision

| Area | Preserve/adapt/extend | Golden archetype | Justification |
| --- | --- | --- | --- |
| Homepage |  |  |  |
| Major listing |  |  |  |
| Major detail |  |  |  |
| Account center |  |  |  |
| Staff/admin dashboard |  |  |  |

Full page-by-page mapping belongs in `productization/UI_ARCHETYPE_MAPPING.md`.

## Controlled Variation Direction

Full visual direction belongs in `productization/VISUAL_DIRECTION.md`.

| Dimension | Selected value | Reason |
| --- | --- | --- |
| Visual personality |  |  |
| Media intensity | LOW / MEDIUM / HIGH |  |
| Information density | LOW / MEDIUM / HIGH |  |
| Card density | LOW / MEDIUM / HIGH |  |
| Hero style |  |  |
| Listing style |  |  |
| Detail style |  |  |
| Composition freedom | LOW / MEDIUM / MEDIUM-HIGH / HIGH |  |
| Brand freedom | LOW / MEDIUM / HIGH |  |

Variation must not be satisfied only by changing primary color. Record at least 3-5 high-impact choices in `VISUAL_DIRECTION.md`.

## Brand Content

| Area | Decision | Status | Notes |
| --- | --- | --- | --- |
| Visual personality |  |  |  |
| Media intensity | placeholder-first | ASSUMED | Do not depend on external stock media. |
| Hero importance |  |  |  |
| Card density |  |  |  |
| Imagery slots |  |  |  |
| Primary terminology |  |  |  |

## Media Behavior

| Slot | Usage | Required? | Placeholder Behavior | Source | Status |
| --- | --- | --- | --- | --- | --- |
| hero |  | no | Use Golden placeholder |  |  |
| banner |  | no | Use Golden placeholder |  |  |
| marketplace card |  | no | Preserve aspect ratio |  |  |
| avatar |  | no | Initials/fallback |  |  |
| gallery |  | no | Empty-state/gallery placeholder |  |  |

## UI Risks

| Risk | Impact | Mitigation | Status |
| --- | --- | --- | --- |
|  |  |  |  |
