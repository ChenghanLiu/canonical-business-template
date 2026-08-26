# ROLE_PERMISSION_MATRIX

## Capability Matrix

| Capability | Description | ADMIN | CUSTOMER_SERVICE | COACH | MEMBER | Data Scope | Workflow Action? | Requirement IDs | Status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| AUTH_LOGIN | Sign in | yes | yes | yes | yes | OWN | no | REQ-AUTH-001 | REQUIRED |
| AUTH_REGISTER_MEMBER | Member self-registration | no | no | no | yes | OWN | no | REQ-AUTH-002 | REQUIRED |
| AUTH_PASSWORD_CHANGE | Change own password | yes | yes | yes | yes | OWN | no | REQ-AUTH-003 | REQUIRED |
| PROFILE_UPDATE_OWN | Edit own profile | no | yes | yes | yes | OWN | no | REQ-PROFILE-001 | REQUIRED |
| USER_MANAGE_MEMBER | Create/read/update/delete members | yes | no | no | no | ALL | yes | REQ-ADMIN-003 | REQUIRED |
| USER_MANAGE_CUSTOMER_SERVICE | Create/read/update/delete customer service users | yes | no | no | no | ALL | yes | REQ-ADMIN-002 | REQUIRED |
| USER_MANAGE_COACH | Create/read/update/delete coaches | yes | no | no | no | ALL | yes | REQ-ADMIN-001 | REQUIRED |
| VENUE_INFO_READ | View venue banners/environment/notices/safety notes | yes | yes | yes | yes | ALL/public | no | REQ-VENUE-001 | REQUIRED |
| VENUE_INFO_MANAGE | Manage carousel, notices, environment, activity notices, safety notes | yes | yes | no | no | ALL | yes | REQ-VENUE-002 | REQUIRED |
| TICKET_PRODUCT_MANAGE | Manage ticket products, capacity, venue number, price, opening hours | yes | yes | no | no | ALL | yes | REQ-TICKET-001 | REQUIRED |
| TICKET_PURCHASE | Purchase venue ticket | no | no | no | yes | OWN | yes | REQ-TICKET-002 | REQUIRED |
| TICKET_ORDER_READ_OWN | View own ticket orders and QR/barcode | no | no | no | yes | OWN | no | REQ-TICKET-003 | REQUIRED |
| TICKET_ORDER_MANAGE | View/process ticket orders | yes | yes | no | no | ALL | yes | REQ-TICKET-004 | REQUIRED |
| COACH_PROFILE_MANAGE | Manage coach profile/service listing and schedule slots | yes | yes | no | no | ALL | yes | REQ-COACH-001 | REQUIRED |
| COACH_READ | View/filter coaches by level | yes | yes | yes | yes | ALL/public | no | REQ-COACH-002 | REQUIRED |
| COACH_BOOKING_CREATE | Book coach schedule slot | no | no | no | yes | OWN | yes | REQ-COACH-003 | REQUIRED |
| COACH_BOOKING_CANCEL_OWN | Cancel own coach booking | no | no | no | yes | OWN | yes | REQ-COACH-004 | REQUIRED |
| COACH_BOOKING_MANAGE | View/cancel/refund coach bookings | yes | yes | no | no | ALL | yes | REQ-COACH-005 | REQUIRED |
| COACH_SCHEDULE_READ_ASSIGNED | View own schedule and booked member info | no | no | yes | no | ASSIGNED | no | REQ-COACH-006 | REQUIRED |
| COACH_COURSE_COMPLETE | Mark assigned course complete | no | no | yes | no | ASSIGNED | yes | REQ-COACH-007 | REQUIRED |
| COACH_WORKLOAD_READ | View completed course history for last month | yes | no | yes | no | ASSIGNED/ALL | no | REQ-COACH-008 | REQUIRED |
| EQUIPMENT_MANAGE | Manage equipment info, price, stock, image, deposit, status | yes | yes | no | no | ALL | yes | REQ-EQUIPMENT-001 | REQUIRED |
| EQUIPMENT_READ | View rentable equipment list/detail | yes | yes | no | yes | ALL/public | no | REQ-EQUIPMENT-002 | REQUIRED |
| EQUIPMENT_INTERACT | Like/favorite equipment | no | no | no | yes | OWN | yes | REQ-EQUIPMENT-003 | UNRESOLVED |
| RENTAL_ORDER_CREATE | Create equipment rental order | no | no | no | yes | OWN | yes | REQ-RENTAL-001 | REQUIRED |
| RENTAL_ORDER_PAY | Pay rental amount and deposit | no | no | no | yes | OWN | yes | REQ-RENTAL-002 | REQUIRED |
| RENTAL_ORDER_READ_OWN | View own rental orders and e-receipts | no | no | no | yes | OWN | no | REQ-RENTAL-003 | REQUIRED |
| RENTAL_ORDER_MANAGE | Manage pickup, extension, return, deposit refund | yes | yes | no | no | ALL | yes | REQ-RENTAL-004 | REQUIRED |
| WALLET_USE | Recharge, pay, view balance/ledger/payment/refund records | no | no | no | yes | OWN | yes | REQ-WALLET-001 | REQUIRED |
| WALLET_REFUND_MANAGE | Process appointment and deposit refunds | yes | yes | no | no | ALL | yes | REQ-WALLET-002 | REQUIRED |
| FORUM_POST | Create image/text posts | no | no | no | yes | OWN | yes | REQ-FORUM-001 | REQUIRED |
| FORUM_COMMENT | Comment/reply/like posts and comments | no | no | no | yes | OWN | yes | REQ-FORUM-002 | REQUIRED |
| FORUM_MODERATE | Moderate/delete forum content | yes | no | no | no | ALL | yes | REQ-FORUM-003 | ASSUMED |
| FEEDBACK_CREATE | Submit issue/suggestion | no | no | no | yes | OWN | yes | REQ-FEEDBACK-001 | REQUIRED |
| FEEDBACK_READ_OWN | View own feedback results/replies | no | no | no | yes | OWN | no | REQ-FEEDBACK-002 | REQUIRED |
| FEEDBACK_REPLY | Reply to feedback with text/image | yes | yes | no | no | ALL | yes | REQ-FEEDBACK-003 | REQUIRED |
| MEDIA_UPLOAD | Upload media into owned/business slots | yes | yes | no | yes | OWN/ALL by module | yes | REQ-MEDIA-001 | REQUIRED |
| MEDIA_MANAGE | Manage/delete media library | yes | yes | no | no | ALL | yes | REQ-MEDIA-002 | ASSUMED |
| DASHBOARD_READ | View platform statistics/charts | yes | no | no | no | ALL | no | REQ-ADMIN-004 | REQUIRED |

## Role Navigation Access

| Navigation Group | Page / Route Concept | ADMIN | CUSTOMER_SERVICE | COACH | MEMBER | Requirement IDs | Status |
| --- | --- | --- | --- | --- | --- | --- | --- |
| EXPLORE | `/`, `/equipment`, `/coaches`, `/tickets`, `/venue` | yes | yes | yes | yes | REQ-VENUE-001, REQ-EQUIPMENT-002 | REQUIRED |
| MY ACTIVITY | `/account`, `/account/rentals`, `/account/coach-bookings`, `/account/tickets`, `/account/wallet` | no | no | no | yes | REQ-PROFILE-001 | REQUIRED |
| COMMUNITY | `/forum`, `/feedback` | no | no | no | yes | REQ-FORUM-001, REQ-FEEDBACK-001 | REQUIRED |
| COACH WORKSPACE | `/coach/schedule`, `/coach/workload`, `/coach/venue` | no | no | yes | no | REQ-COACH-006 | REQUIRED |
| OPERATIONS | `/service/rentals`, `/service/tickets`, `/service/coach-bookings` | no | yes | no | no | REQ-RENTAL-004, REQ-TICKET-004 | REQUIRED |
| CONTENT & SERVICES | `/service/venue`, `/service/equipment`, `/service/coaches`, `/service/tickets` | no | yes | no | no | REQ-VENUE-002 | REQUIRED |
| SUPPORT | `/service/feedback` | no | yes | no | no | REQ-FEEDBACK-003 | REQUIRED |
| PEOPLE & ACCESS | `/admin/members`, `/admin/customer-service`, `/admin/coaches` | yes | no | no | no | REQ-ADMIN-001 | REQUIRED |
| ANALYTICS | `/admin/dashboard` | yes | no | no | no | REQ-ADMIN-004 | REQUIRED |

## Permission Conflicts Or Open Questions

| ID | Capability | Issue | Affected Roles | Status |
| --- | --- | --- | --- | --- |
| UNR-PERM-001 | EQUIPMENT_INTERACT | Source mentions likes/favorites fields but not whether member UI needs like, favorite, or both | MEMBER | UNRESOLVED |
| UNR-PERM-002 | MEDIA_MANAGE | Customer service uploads operational media; whether they may delete all media library assets is not explicit | CUSTOMER_SERVICE | ASSUMED |
| UNR-PERM-003 | FORUM_MODERATE | Admin moderation is not stated but usually required for operations systems | ADMIN | ASSUMED |
