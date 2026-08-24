# Implementation Status

This status mirrors the current runtime after the final hardening pass on 2026-08-22. It records what is runnable and verified now, not what could be finished later.

## Runtime Coverage

| Module | Current Runtime Basis | Reusable Completeness |
| --- | --- | --- |
| IDENTITY | Real users, roles, permissions, JWT, profile, role assignment | 95% |
| MEDIA | Persistent uploads, owner binding, metadata, cover, reorder, public/owned reads; catalog/banner/announcement/forum/feedback/user/review/task owners supported | 90% |
| CONTENT | Announcements, banners, public reads, admin management, media slot support | 85% |
| CATEGORY | First-class entity, migration, CRUD API, admin table, catalog relation | 88% |
| CATALOG | Resource-backed catalog CRUD/list/detail/media with category relation and public detail reviews | 84% |
| RESERVATION | Create/approve/reject/activate/complete/cancel, history records, notifications, invalid-transition tests | 87% |
| ORDER | Demo order create/pay/fulfill/complete/cancel/refund endpoints and admin actions | 82% |
| TASK | First-class task entity, lifecycle API, notes, assignment hooks, notifications, admin/user surfaces | 83% |
| REVIEW | First-class entity, ownership, eligibility strategy, eligible target picker, public cards, admin moderation, media binding/render | 85% |
| FEEDBACK | Submit/list/reply/status behavior with media owner authorization | 80% |
| FORUM | Posts/comments/likes/moderation/media authorization | 80% |
| WALLET_DEMO | Balance and ledger behavior | 85% |
| NOTIFICATION_IN_APP | Persistent notifications, own-read API, admin create, mark read/all read | 86% |
| DASHBOARD | Structured backend contract plus Executive, Operational, Personal Workspace, Account Center frontend archetypes | 84% |

## Remaining Blockers

- Real 390px visual/browser QA remains incomplete because the available in-app browser runtime ignored viewport resize requests and stayed at 1280x720.
- The runtime still has major inherited aggregation files: `Entities.java`, `Services.java`, `Controllers.java`, and `Repositories.java`. Review and Dashboard service logic were split into focused files, but the canonical runtime still primarily depends on aggregation-file structure.
- Compatibility permissions remain (`RESOURCE_*`, `BOOKING_*`, `RENTAL_*`) alongside canonical module concepts. Manifests were corrected to avoid over-claiming, but auth naming is not fully cleaned up.
- The conversion validator returns `MANUAL_REVIEW_REQUIRED`, with warnings for generic copy, feature/media wiring, and manual visual QA.
- The generic `AdminTableView.vue` still owns many admin modules; Reviews now has a dedicated admin surface, but Catalog/Reservation/Order/Task/Feedback/Content still use the generic conditional table surface.

The template is materially stronger and usable for more regression exploration, but it does not pass the strict hard gates for declaring V1 ready.
