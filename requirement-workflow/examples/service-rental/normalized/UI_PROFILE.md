# UI_PROFILE

Golden UI references read:

- `UI_SYSTEM.md`
- `UI_VARIANTS.md`
- `UI_CONVERSION_RULES.md`

## Selected Profile

| Setting | Selected Value | Existing Variant? | Reason | Requirement IDs | Status |
| --- | --- | --- | --- | --- | --- |
| brandPreset | `warm` | yes | Community rental should feel friendly without becoming decorative | REQ-UI-001 | ASSUMED |
| navigationVariant | `mega_overlay` | yes | Default Golden Master navigation | REQ-UI-002 | REQUIRED |
| homeVariant | `hero_marketplace` | yes | Equipment browsing is marketplace-like | REQ-EQUIPMENT-001 | REQUIRED |
| listingVariant | `marketplace_grid` | yes | Equipment has price, availability, cover image, CTA | REQ-EQUIPMENT-001 | REQUIRED |
| detailVariant | `commerce_detail` | yes | Equipment detail supports pricing, deposit, booking | REQ-EQUIPMENT-001 | REQUIRED |
| userCenterVariant | `account_hub` | yes | Member profile, wallet, bookings, feedback | REQ-MEMBER-001 | REQUIRED |
| dashboardVariant | `operations` | yes | Staff/Admin need pending pickup/return work | REQ-ADMIN-001 | REQUIRED |
| adminDensity | `comfortable` | yes | Mixed media/content management with moderate density | REQ-UI-003 | ASSUMED |

## Brand Content

| Area | Decision | Status | Notes |
| --- | --- | --- | --- |
| Visual personality | friendly, practical, local community | ASSUMED | Source says friendly but operational |
| Media intensity | medium, placeholder-first | REQUIRED | Uploaded images are needed but no assets provided |
| Hero importance | medium | ASSUMED | Catalog matters more than marketing copy |
| Card density | comfortable marketplace cards | REQUIRED | Equipment has cover/price/availability |
| Imagery slots | hero, equipment cover, equipment gallery, avatar | REQUIRED | Source mentions cover/gallery and profile |
| Primary terminology | Equipment, Booking, Wallet, Feedback | REQUIRED | Derived from source |
