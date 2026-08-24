# PAGE_MAP

## Public / User Navigation

| Group | Route Concept | Page Title | Allowed Roles | Purpose | Backend Modules / APIs | UI Archetype | Major Actions | Media Needs | Requirement IDs | Status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EXPLORE | `/` | Equipment Home | VISITOR, MEMBER | Promote and browse equipment | Equipment, Media, Banner | hero_marketplace | search, filter, open detail | hero, equipment cover | REQ-EQUIPMENT-001 | REQUIRED |
| EXPLORE | `/resources/:id` | Equipment Detail | VISITOR, MEMBER | Show equipment details and booking CTA | Equipment, Booking, Media | commerce_detail | view gallery, book | cover, gallery | REQ-EQUIPMENT-001 | REQUIRED |
| MY ACTIVITY | `/account` | Account Hub | MEMBER | Profile, wallet, bookings | User, Wallet, Booking | account_hub | view profile, bookings, wallet | avatar | REQ-MEMBER-001 | REQUIRED |
| MY ACTIVITY | `/bookings` | My Bookings | MEMBER | Manage own bookings | Booking, Wallet | data_list | pay, cancel | none | REQ-BOOKING-001 | REQUIRED |
| ACCOUNT | `/feedback` | Feedback | MEMBER | Submit feedback | Feedback | form/list | create feedback | optional attachment unresolved | REQ-FEEDBACK-001 | REQUIRED |

## Admin Navigation

| Group | Route Concept | Page Title | Allowed Roles | Purpose | Backend Modules / APIs | UI Archetype | Major Actions | Media Needs | Requirement IDs | Status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| OPERATIONS | `/admin/bookings` | Booking Operations | ADMIN, STAFF | Pickup/return operations | Booking, Wallet | operations table | confirm pickup, confirm return | none | REQ-BOOKING-005 | REQUIRED |
| OPERATIONS | `/admin/equipment` | Equipment Management | ADMIN | Manage equipment catalog | Equipment, Category, Media | CRUD table/drawer | create, edit, disable, delete | cover, gallery | REQ-EQUIPMENT-002 | REQUIRED |
| PEOPLE & ACCESS | `/admin/users` | People & Access | ADMIN | Manage members and staff | User, Role | data table | create staff, manage users | avatar optional | REQ-ADMIN-001 | REQUIRED |
| CONTENT & MEDIA | `/admin/media` | Media Library | ADMIN | Manage uploaded media | Media | media library | upload, preview, delete, attach | all media slots | REQ-MEDIA-001 | REQUIRED |
| CONTENT & MEDIA | `/admin/announcements` | Announcements | ADMIN | Manage announcements | Announcement, Media | CRUD table/drawer | create, edit, publish | cover optional | REQ-CONTENT-001 | REQUIRED |
| CONTENT & MEDIA | `/admin/banners` | Banners | ADMIN | Manage homepage banners | Banner, Media | CRUD table/drawer | create, edit, publish | banner image | REQ-CONTENT-002 | REQUIRED |
