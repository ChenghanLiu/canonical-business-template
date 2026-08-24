# PAGE_MAP

## Public / Member Navigation

| Group | Route Concept | Page Title | Allowed Roles | Purpose | Backend Modules / APIs | UI Archetype | Major Actions | Media Needs | Requirement IDs | Status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EXPLORE | `/` | Ski Resort Home | VISITOR, MEMBER, COACH, CUSTOMER_SERVICE, ADMIN | Venue carousel, environment, activity notices, featured tickets/equipment/coaches | VenueInfo, Banner, Announcement, SkiEquipment, CoachProfile | hero_marketplace | browse, search, navigate | VENUE/BANNER, VENUE/ENVIRONMENT | REQ-VENUE-001 | REQUIRED |
| EXPLORE | `/venue` | Venue Information | VISITOR, MEMBER, COACH | Venue environment, notices, safety notes, opening hours | VenueInfo, Announcement, Media | information_detail | view notices/safety/opening hours | VENUE/ENVIRONMENT, ANNOUNCEMENT/COVER | REQ-VENUE-001 | REQUIRED |
| EXPLORE | `/equipment` | Equipment Rental | VISITOR, MEMBER | Browse rentable equipment list | SkiEquipment, Media | marketplace_grid | filter, view detail | SKI_EQUIPMENT/COVER | REQ-EQUIPMENT-002 | REQUIRED |
| EXPLORE | `/equipment/:id` | Equipment Detail | VISITOR, MEMBER | View price/deposit/stock and create rental | SkiEquipment, RentalOrder, Wallet, Media | commerce_detail | select hourly rental period, create order, pay | SKI_EQUIPMENT/COVER/GALLERY | REQ-RENTAL-001 | REQUIRED |
| EXPLORE | `/coaches` | Coach Booking | VISITOR, MEMBER | View coaches by beginner/intermediate/advanced level | CoachProfile, CoachScheduleSlot, Media | marketplace_grid | filter by level, open coach | COACH/AVATAR | REQ-COACH-002 | REQUIRED |
| EXPLORE | `/coaches/:id` | Coach Detail | MEMBER | Select schedule slot and book | CoachProfile, CoachScheduleSlot, CoachBooking, Wallet | service_detail | select slot, fill info, pay | COACH/AVATAR | REQ-COACH-003 | REQUIRED |
| EXPLORE | `/tickets` | Venue Tickets | MEMBER | Buy venue admission by date | TicketProduct, TicketOrder, Wallet | marketplace_grid | select date, quantity, pay | optional venue image | REQ-TICKET-002 | REQUIRED |
| MY ACTIVITY | `/account` | Member Center | MEMBER | Profile, password, wallet, orders, posts | User, Wallet, Orders, Forum | account_hub | edit profile, reset password, view summaries | USER/AVATAR | REQ-PROFILE-001 | REQUIRED |
| MY ACTIVITY | `/account/rentals` | My Rental Orders | MEMBER | View rental orders and e-receipts | RentalOrder | data_list | view receipt/status | none | REQ-RENTAL-003 | REQUIRED |
| MY ACTIVITY | `/account/coach-bookings` | My Coach Bookings | MEMBER | View/cancel coach appointments and completion status | CoachBooking, Wallet | data_list | cancel eligible booking | none | REQ-COACH-004 | REQUIRED |
| MY ACTIVITY | `/account/tickets` | My Tickets | MEMBER | View ticket orders and QR/barcode | TicketOrder | data_list | show voucher | QR/barcode generated graphic | REQ-TICKET-003 | REQUIRED |
| MY ACTIVITY | `/account/wallet` | Wallet | MEMBER | Balance, recharge, ledger, payments, refunds, deposit notes | Wallet, WalletTransaction | account_hub/data_list | recharge, view records | none | REQ-WALLET-001 | REQUIRED |
| COMMUNITY | `/forum` | Ski Forum | MEMBER | Member posts/comments/replies/likes | ForumPost, ForumComment, ForumLike, Media | content_discovery | create post, comment, reply, like | FORUM_POST/ATTACHMENT | REQ-FORUM-001 | REQUIRED |
| SUPPORT | `/feedback` | Online Feedback | MEMBER | Submit questions/suggestions and view replies | Feedback, FeedbackReply, Media | form/list | create feedback, view result | FEEDBACK/ATTACHMENT | REQ-FEEDBACK-001 | REQUIRED |

## Customer Service Navigation

| Group | Route Concept | Page Title | Allowed Roles | Purpose | Backend Modules / APIs | UI Archetype | Major Actions | Media Needs | Requirement IDs | Status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ACCOUNT | `/service/account` | Customer Service Profile | CUSTOMER_SERVICE | Edit profile/password | User, CustomerServiceProfile | account_hub | edit profile, password | USER/AVATAR optional | REQ-PROFILE-002 | REQUIRED |
| CONTENT & SERVICES | `/service/venue` | Venue Content Management | CUSTOMER_SERVICE | Manage carousel, notices, environment, activity notices, safety notes | VenueInfo, Banner, Announcement, Media | CRUD table/drawer | upload, publish, edit, unpublish | VENUE/BANNER, VENUE/ENVIRONMENT | REQ-VENUE-002 | REQUIRED |
| CONTENT & SERVICES | `/service/tickets` | Ticket Product Management | CUSTOMER_SERVICE | Upload/manage venue tickets | TicketProduct | CRUD table/drawer | set capacity, venue no, price, hours, shelf status | optional image | REQ-TICKET-001 | REQUIRED |
| CONTENT & SERVICES | `/service/equipment` | Equipment Management | CUSTOMER_SERVICE | Upload/manage equipment | SkiEquipment, EquipmentCategory, Media | CRUD table/drawer | create, edit, set stock/status/images | SKI_EQUIPMENT/COVER/GALLERY | REQ-EQUIPMENT-001 | REQUIRED |
| CONTENT & SERVICES | `/service/coaches` | Coach Service Management | CUSTOMER_SERVICE | Upload/manage coach info and course slots | CoachProfile, CoachScheduleSlot, Media | CRUD table/drawer | create coach listing, schedule slots | COACH/AVATAR | REQ-COACH-001 | REQUIRED |
| OPERATIONS | `/service/ticket-orders` | Ticket Orders | CUSTOMER_SERVICE | View/process ticket orders | TicketOrder | operations table | inspect, process | QR/barcode display | REQ-TICKET-004 | REQUIRED |
| OPERATIONS | `/service/coach-bookings` | Coach Booking Orders | CUSTOMER_SERVICE | View/cancel/refund coach appointments | CoachBooking, Wallet | operations table | cancel, refund, view refund status | none | REQ-COACH-005 | REQUIRED |
| OPERATIONS | `/service/rental-orders` | Rental Orders | CUSTOMER_SERVICE | Pickup, extension, return, deposit refund | RentalOrder, Wallet | operations table/workflow detail | mark picked up, process return, fill refund amount/remark | receipt display | REQ-RENTAL-004 | REQUIRED |
| SUPPORT | `/service/feedback` | Feedback Reply Queue | CUSTOMER_SERVICE | Reply member messages | Feedback, FeedbackReply, Media | operations table/form | reply text/image, close | FEEDBACK/ATTACHMENT | REQ-FEEDBACK-003 | REQUIRED |
| CONTENT & MEDIA | `/service/media` | Media Library | CUSTOMER_SERVICE | Manage uploaded operational media | MediaAsset | media library | upload, preview, metadata, delete if allowed | all service media | REQ-MEDIA-002 | ASSUMED |

## Coach Navigation

| Group | Route Concept | Page Title | Allowed Roles | Purpose | Backend Modules / APIs | UI Archetype | Major Actions | Media Needs | Requirement IDs | Status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ACCOUNT | `/coach/account` | Coach Profile | COACH | Edit profile/password | User, CoachProfile | account_hub | edit profile, password | COACH/AVATAR | REQ-PROFILE-003 | REQUIRED |
| EXPLORE | `/coach/venue` | Venue Notices | COACH | View notices and safety notes | VenueInfo, Announcement | information_detail | read notices | ANNOUNCEMENT/COVER optional | REQ-VENUE-001 | REQUIRED |
| COACH WORKSPACE | `/coach/schedule` | Course Schedule | COACH | View availability/booked slots and member info | CoachScheduleSlot, CoachBooking | data_list/calendar-like | view member, mark complete | none | REQ-COACH-006 | REQUIRED |
| COACH WORKSPACE | `/coach/workload` | Workload History | COACH | View completed orders within one month | CoachBooking | analytics/data_list | filter last month completed courses | none | REQ-COACH-008 | REQUIRED |

## Admin Navigation

| Group | Route Concept | Page Title | Allowed Roles | Purpose | Backend Modules / APIs | UI Archetype | Major Actions | Media Needs | Requirement IDs | Status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ACCOUNT | `/admin/account` | Admin Account | ADMIN | Change password | User | account_hub | password change | none | REQ-AUTH-003 | REQUIRED |
| PEOPLE & ACCESS | `/admin/coaches` | Coach Management | ADMIN | Coach CRUD | User, CoachProfile, Role | data table/CRUD drawer | add, delete, modify, query | COACH/AVATAR | REQ-ADMIN-001 | REQUIRED |
| PEOPLE & ACCESS | `/admin/customer-service` | Customer Service Management | ADMIN | Customer service CRUD | User, CustomerServiceProfile, Role | data table/CRUD drawer | add, delete, modify, query | USER/AVATAR optional | REQ-ADMIN-002 | REQUIRED |
| PEOPLE & ACCESS | `/admin/members` | Member Management | ADMIN | Member CRUD | User, MemberProfile, Wallet | data table/CRUD drawer | add, delete, modify, query | USER/AVATAR optional | REQ-ADMIN-003 | REQUIRED |
| ANALYTICS | `/admin/dashboard` | Operations Dashboard | ADMIN | Data charts and totals | Dashboard queries, RentalOrder, TicketOrder, SkiEquipment | analytics/operations | view statistics | charts | REQ-ADMIN-004 | REQUIRED |
| PEOPLE & ACCESS | `/admin/roles` | Role Permission Matrix | ADMIN | Inspect RBAC | Role, Permission | data table | review permissions | none | REQ-AUTH-001 | ASSUMED |

## Pages Excluded From This Customer System

| Golden Master Page / Module | Reason Excluded | Status |
| --- | --- | --- |
| Generic `/admin/resources` label | Replaced by ski equipment/coach/ticket domain pages | REQUIRED |
| Generic `/admin/orders` label | Replaced or domain-adapted into ticket orders | REQUIRED |
| Generic `/admin/bookings` label | Replaced or domain-adapted into coach bookings | REQUIRED |
