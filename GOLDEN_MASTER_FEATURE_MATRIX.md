# Golden Master Feature Matrix

| Module | Backend | Frontend | Permission | Primary Role | API Connected | UI System Integrated | Automated Test | Manual QA | Status |
|---|---|---|---|---|---|---|---|---|---|
| Auth | `/api/auth/*` | Login/register, route guard, account security | authenticated | All | Yes | Yes | Yes | Required | Integrated |
| Account/Profile | `/api/auth/me`, `/api/auth/password`, `/api/media` `USER/AVATAR` | `/account` | authenticated, owner-bound media | USER | Yes | Yes | Yes | Required | Integrated |
| Users | `/api/admin/users` | `/admin/users` | `USER_MANAGE` | ADMIN | Yes | Yes | Yes | Required | Integrated |
| Roles/Permissions | `/api/admin/users/roles`, `/permissions` | `/admin/roles` | `USER_MANAGE` | ADMIN | Read-only | Yes | Yes | Required | Reference |
| Resources | `/api/public/resources`, `/api/resources`, `/api/public/media`, `/api/media` `RESOURCE/COVER`,`RESOURCE/GALLERY` | `/resources`, `/resources/:id`, `/admin/resources` | `RESOURCE_READ`, `RESOURCE_MANAGE` | USER, STAFF | Yes | Yes | Yes | Required | Integrated |
| Booking | `/api/bookings` | resource detail, `/account`, `/admin/bookings` | `BOOKING_CREATE`, `BOOKING_READ_*`, `BOOKING_APPROVE` | USER, STAFF | Yes | Yes | Yes | Required | Integrated |
| Orders | `/api/orders` | resource detail, `/account`, `/admin/orders` | `ORDER_CREATE`, `ORDER_MANAGE` | USER, STAFF | Yes | Yes | Yes | Required | Integrated |
| Rentals | `/api/rentals` | resource detail, `/account`, `/admin/rentals` | `RENTAL_CREATE`, `RENTAL_MANAGE` | USER, STAFF | Yes | Yes | Yes | Required | Integrated |
| Wallet | `/api/wallet` | `/account` | `WALLET_USE` | USER | Yes | Yes | Yes | Required | Integrated |
| Forum | `/api/forum`, `/api/media` `FORUM_POST/ATTACHMENT` | `/forum` | public read, `FORUM_POST`, `FORUM_MODERATE` | USER, STAFF | Yes | Yes | Yes | Required | Integrated |
| Feedback | `/api/feedback`, `/api/media` `FEEDBACK/ATTACHMENT` | `/feedback`, `/account`, `/admin/feedback` | `FEEDBACK_CREATE`, `FEEDBACK_MANAGE` | USER, STAFF | Yes | Yes | Yes | Required | Integrated |
| Announcements | `/api/public/announcements`, `/api/content/announcements`, `/api/media` `ANNOUNCEMENT/COVER` | home, dashboard, `/admin/content` | `ANNOUNCEMENT_MANAGE` | STAFF | Yes | Yes | Yes | Required | Integrated |
| Banners | `/api/public/banners`, `/api/content/banners`, `/api/media` `BANNER/IMAGE` | home, `/admin/banners` | `BANNER_MANAGE` | STAFF | Yes | Yes | Yes | Required | Integrated |
| Dashboard | `/api/admin/dashboard` | `/admin` | `DASHBOARD_READ` | ADMIN, STAFF | Yes | Yes | Yes | Required | Integrated |
| Media | `/api/media`, `/api/media/owned`, `/api/public/media`, `/uploads/{name}` | `/admin/media`, `EntityMediaEditor`, media components | owner-bound permissions, `MEDIA_MANAGE` for library | All | Yes | Yes | Yes | Required | Integrated |
| Uploads | `/api/files`, `/api/media`, `/uploads/{name}` | business media editor, uploader/gallery | owner-bound upload, `MEDIA_MANAGE` library | All | Yes | Yes | Yes | Required | Integrated |

Manual QA must cover normal app pages, not only `/ui-showcase`.
