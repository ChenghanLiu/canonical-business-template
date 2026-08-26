# UI_PROFILE

Golden UI references read:

- `UI_SYSTEM.md`
- `UI_VARIANTS.md`
- `UI_CONVERSION_RULES.md`

## Selected Profile

| Setting | Selected Value | Existing Variant? | Reason | Requirement IDs | Status |
| --- | --- | --- | --- | --- | --- |
| brandPreset | `outdoor` | yes | Ski resort, sports, rentals, and venue visuals match the outdoor preset | REQ-UI-001 | REQUIRED |
| navigationVariant | `mega_overlay` | yes | Four-role system needs wide workspace and permission-aware structured navigation | REQ-UI-002 | ASSUMED |
| homeVariant | `hero_marketplace` | yes | Public/member entry should promote venue, tickets, equipment, and coach services | REQ-VENUE-001, REQ-EQUIPMENT-002 | REQUIRED |
| listingVariant | `marketplace_grid` | yes | Equipment, tickets, and coaches are visual, filterable sellable/bookable items | REQ-EQUIPMENT-002, REQ-COACH-002 | REQUIRED |
| detailVariant | `commerce_detail` | yes | Equipment/tickets need price, deposit/capacity, CTA, and media | REQ-RENTAL-001, REQ-TICKET-002 | REQUIRED |
| userCenterVariant | `account_hub` | yes | Member center aggregates rentals, coach bookings, tickets, wallet, posts, and profile | REQ-PROFILE-001 | REQUIRED |
| dashboardVariant | `operations` | yes | Customer service needs pending operational queues and admin needs problem/status summaries | REQ-RENTAL-004, REQ-ADMIN-004 | REQUIRED |
| adminDensity | `compact` | yes | Admin/customer-service screens include dense order queues and analytics | REQ-ADMIN-004 | ASSUMED |

## Brand Content

| Area | Decision | Status | Notes |
| --- | --- | --- | --- |
| Visual personality | outdoor, high-energy, trustworthy, operational | REQUIRED | Ski resort domain |
| Media intensity | high, placeholder-first | REQUIRED | Venue banners, environment, equipment, coach photos, forum/feedback images |
| Hero importance | high for public/member home | REQUIRED | Venue carousel and promotion are explicit |
| Card density | comfortable public cards, compact admin tables | REQUIRED | Mixed public marketplace and operations queues |
| Imagery slots | venue hero/banner, environment gallery, equipment cover/gallery, coach avatar, forum attachment, feedback attachment, user avatar | REQUIRED | Media requirements |
| Primary terminology | Equipment, Tickets, Coaches, Rentals, Wallet, Forum, Feedback | REQUIRED | Normalized terms |

## Media Behavior

| Slot | Usage | Required? | Placeholder Behavior | Source | Status |
| --- | --- | --- | --- | --- | --- |
| `VENUE/BANNER` | Public carousel | yes | placeholder until customer-supplied | venue carousel | REQUIRED |
| `VENUE/ENVIRONMENT` | Venue environment/gallery | no | placeholder grid | venue environment | REQUIRED |
| `ANNOUNCEMENT/COVER` | Activity notice/announcement cover | no | text-first fallback | notifications | ASSUMED |
| `SKI_EQUIPMENT/COVER` | Equipment card/detail image | yes | equipment placeholder | equipment image | REQUIRED |
| `SKI_EQUIPMENT/GALLERY` | Equipment detail supporting images | no | empty gallery state | equipment detail | ASSUMED |
| `COACH/AVATAR` | Coach list/profile photo | yes | initials/avatar fallback | coach photo | REQUIRED |
| `FORUM_POST/ATTACHMENT` | Forum post images | no | text-only allowed | text + image posts | REQUIRED |
| `FEEDBACK/ATTACHMENT` | Member/service feedback images | no | text-only allowed | text/image reply | REQUIRED |
| `USER/AVATAR` | Member/staff/coach profile image | no | initials fallback | profile info upload does not explicitly say avatar | ASSUMED |

## UI Risks

| Risk | Impact | Mitigation | Status |
| --- | --- | --- | --- |
| Four role navigation can become crowded | Poor discoverability | Use permission-aware mega overlay groups, not global sidebars | ASSUMED |
| QR/barcode entry process unresolved | Ticket page may overpromise validation | Label as voucher display until scanning workflow clarified | UNRESOLVED |
| Payment provider unspecified | Checkout UI may imply real gateway | Use neutral wallet/demo payment copy unless provider supplied | ASSUMED |
