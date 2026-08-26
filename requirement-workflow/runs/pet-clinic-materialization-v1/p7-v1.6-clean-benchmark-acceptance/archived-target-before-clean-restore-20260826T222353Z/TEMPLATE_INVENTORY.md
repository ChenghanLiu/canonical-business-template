# Template Inventory

## Auth And RBAC

Entities:

- `User`
- `Role`
- `Permission`

Endpoints:

- `POST /api/auth/login`
- `POST /api/auth/register`
- `GET /api/auth/me`
- `PUT /api/auth/password`
- `POST /api/auth/logout`
- `GET/POST/PUT /api/admin/users`
- `GET /api/admin/users/roles`
- `GET /api/admin/users/permissions`

Permissions:

- `USER_READ`
- `USER_MANAGE`

Depends on:

- none

Safe to remove:

- No

Customer customization:

- role seeds
- role names
- permission mappings
- registration enabled flag

## Resource

Entities:

- `ManagedResource`

Endpoints:

- `GET /api/public/resources`
- `GET /api/public/resources/{id}`
- `GET /api/resources`
- `POST /api/resources`
- `PUT /api/resources/{id}`
- `DELETE /api/resources/{id}`

Permissions:

- `RESOURCE_READ`
- `RESOURCE_MANAGE`

Depends on:

- Auth for admin CRUD
- Upload optional for images

Safe to remove:

- No for most operations templates; this is the primary customer-replaceable reference entity.

Customer customization:

- rename to customer entity
- fields
- categories
- status values
- availability logic

## Booking

Entities:

- `Booking`

Endpoints:

- `POST /api/bookings`
- `GET /api/bookings/mine`
- `GET /api/bookings`
- `POST /api/bookings/{id}/approve`
- `POST /api/bookings/{id}/reject`
- `POST /api/bookings/{id}/cancel`

Permissions:

- `BOOKING_CREATE`
- `BOOKING_READ_OWN`
- `BOOKING_READ_ALL`
- `BOOKING_APPROVE`

Depends on:

- Auth
- Resource

Safe to remove:

- Yes, if the customer system has no reservations.

Customer customization:

- approval mode
- conflict rules
- time granularity
- booking statuses
- resource/service relation

## Order

Entities:

- `CustomerOrder`
- `OrderItem`

Endpoints:

- `POST /api/orders`
- `GET /api/orders/mine`
- `GET /api/orders`
- `POST /api/orders/{id}/pay-demo`

Permissions:

- `ORDER_CREATE`
- `ORDER_MANAGE`

Depends on:

- Auth
- Resource optional through `resourceId`

Safe to remove:

- Yes

Customer customization:

- item fields
- order number format
- business status lifecycle
- payment abstraction

## Rental

Entities:

- `Rental`

Endpoints:

- `POST /api/rentals`
- `GET /api/rentals/mine`
- `GET /api/rentals`
- `POST /api/rentals/{id}/status/{status}`

Permissions:

- `RENTAL_CREATE`
- `RENTAL_MANAGE`

Depends on:

- Auth
- Resource

Safe to remove:

- Yes

Customer customization:

- lifecycle transitions
- pricing/deposit fields
- overdue rules
- pickup/return workflow

## Wallet

Entities:

- `Wallet`
- `WalletTransaction`

Endpoints:

- `GET /api/wallet`
- `GET /api/wallet/transactions`
- `POST /api/wallet/recharge`
- `POST /api/wallet/debit`
- `POST /api/wallet/refund`

Permissions:

- `WALLET_USE`

Depends on:

- Auth

Safe to remove:

- Yes

Customer customization:

- transaction types
- balance rules
- deposit/refund linkage

## Forum

Entities:

- `ForumPost`
- `ForumComment`
- `ForumLike`

Endpoints:

- `GET /api/forum/posts`
- `POST /api/forum/posts`
- `GET /api/forum/posts/mine`
- `GET /api/forum/posts/{id}/comments`
- `POST /api/forum/posts/{id}/comments`
- `POST /api/forum/posts/{id}/like`
- `DELETE /api/forum/posts/{id}`

Permissions:

- `FORUM_POST`
- `FORUM_MODERATE`

Depends on:

- Auth
- Upload optional for images

Safe to remove:

- Yes

Customer customization:

- post fields
- moderation rules
- like behavior
- display layout

## Feedback

Entities:

- `Feedback`

Endpoints:

- `POST /api/feedback`
- `GET /api/feedback/mine`
- `GET /api/feedback`
- `POST /api/feedback/{id}/reply`

Permissions:

- `FEEDBACK_CREATE`
- `FEEDBACK_MANAGE`

Depends on:

- Auth
- Upload optional for images

Safe to remove:

- Yes

Customer customization:

- status lifecycle
- reply workflow
- categorization

## Announcements

Entities:

- `Announcement`

Endpoints:

- `GET /api/public/announcements`
- `GET /api/content/announcements`
- `POST /api/content/announcements`

Permissions:

- `ANNOUNCEMENT_MANAGE`

Depends on:

- Auth for management

Safe to remove:

- Yes

Customer customization:

- content fields
- publishing rules
- placement

## Banners

Entities:

- `Banner`

Endpoints:

- `GET /api/public/banners`
- `GET /api/content/banners`
- `POST /api/content/banners`

Permissions:

- `BANNER_MANAGE`

Depends on:

- Auth for management
- Upload optional for images

Safe to remove:

- Yes

Customer customization:

- image requirements
- link behavior
- sort/display rules

## Dashboard

Entities:

- none dedicated

Endpoints:

- `GET /api/admin/dashboard`

Permissions:

- `DASHBOARD_READ`

Depends on:

- Auth
- User, Resource, Booking, Order summary queries

Safe to remove:

- Yes

Customer customization:

- statistics queries
- chart panels
- recent activity model

## Upload

Entities:

- `MediaAsset`

Endpoints:

- `POST /api/files`
- `GET /api/media`
- `POST /api/media`
- `GET /api/media/owned`
- `GET /api/public/media`
- `PUT /api/media/{id}`
- `DELETE /api/media/{id}`
- `GET /uploads/{name}`

Permissions:

- owner-scoped authenticated upload
- public read by generated URL
- business upload requires the relevant business permission or ownership
- media library management requires `MEDIA_MANAGE`

Depends on:

- Auth for upload
- Docker `uploads` volume

Safe to remove:

- Yes, if no images/files are required.

Customer customization:

- file types
- size limit
- storage path
- image processing
- cover/gallery association conventions
- alt text and captions

Golden Master media slots:

- `RESOURCE/COVER`, `RESOURCE/GALLERY`
- `BANNER/IMAGE`
- `ANNOUNCEMENT/COVER`
- `FORUM_POST/ATTACHMENT`
- `FEEDBACK/ATTACHMENT`
- `USER/AVATAR`

## Golden Master Real Frontend Routes

Normal application routes:

- `/`: API-connected home with featured resources, announcements, banners, and forum preview.
- `/resources`: public resource browsing with search/filter/pagination.
- `/resources/:id`: resource detail with booking, order, and rental creation.
- `/account`: user center for profile, wallet, bookings, orders, rentals, support, and password change.
- `/forum`: public community read plus authenticated post/comment/like and moderation controls.
- `/feedback`: authenticated support creation and own feedback history.

Management routes:

- `/admin`: real dashboard metrics.
- `/admin/users`: user and role assignment management.
- `/admin/roles`: read-only RBAC role/permission matrix.
- `/admin/resources`: resource CRUD with cover and gallery media.
- `/admin/bookings`: booking queue approve/reject.
- `/admin/orders`: order inspection and local paid transition.
- `/admin/rentals`: rental lifecycle transitions.
- `/admin/feedback`: support reply queue.
- `/admin/content`: announcement management with optional cover media.
- `/admin/banners`: banner management with image media.
- `/admin/media`: media upload, preview, filtering, metadata, cover, delete, and reorder.

Seed migrations:

- `V1__initial_schema.sql`: base schema.
- `V2__seed_template_data.sql`: original roles, permissions, accounts, and starter data.
- `V3__media_assets.sql`: media table and `MEDIA_MANAGE`.
- `V4__golden_master_reference_data.sql`: neutral Golden Master reference data.
- `V5__fix_demo_account_passwords.sql`: aligns local demo password hashes with documented credentials.

## Entity Classification

Stable infrastructure entities:

- `User`
- `Role`
- `Permission`

Reusable module entities:

- `Booking`
- `CustomerOrder`
- `OrderItem`
- `Rental`
- `Wallet`
- `WalletTransaction`
- `ForumPost`
- `ForumComment`
- `ForumLike`
- `Feedback`
- `Announcement`
- `Banner`

Reference/customer-replaceable entity:

- `ManagedResource`

All entity names and fields are neutral. No ski, wine, pet, dormitory, or other customer-specific semantics remain.
