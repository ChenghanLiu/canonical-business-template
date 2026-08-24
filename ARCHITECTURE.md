# Architecture

## Structure

- `backend`: Spring Boot 3, Java 21, Maven, Spring Security, JPA, Flyway, MySQL.
- `frontend`: Vue 3, TypeScript, Vite, Vue Router, Pinia, Axios, Element Plus.
- `docker-compose.yml`: MySQL, backend, frontend/Nginx.
- `backend/src/main/java/com/example/ops/model`: compact reusable reference implementation.
- `backend/src/main/java/com/example/ops/domain`: explicit customer-specific extension area.

## Auth And RBAC

Roles are database records, not Java enums. The seeded presets are `ADMIN`, `STAFF`, and `USER`, but future projects can rename, add, or remove roles through migrations and admin UI.

Permissions are capability-oriented:

- `USER_MANAGE`
- `RESOURCE_READ`, `RESOURCE_MANAGE`
- `BOOKING_CREATE`, `BOOKING_READ_OWN`, `BOOKING_READ_ALL`, `BOOKING_APPROVE`
- `ORDER_CREATE`, `ORDER_MANAGE`
- `RENTAL_CREATE`, `RENTAL_MANAGE`
- `WALLET_USE`
- `FORUM_POST`, `FORUM_MODERATE`
- `FEEDBACK_CREATE`, `FEEDBACK_MANAGE`
- `ANNOUNCEMENT_MANAGE`, `BANNER_MANAGE`
- `DASHBOARD_READ`

Backend method security uses `@PreAuthorize`. The frontend menu checks the same permissions from `/api/auth/me`.

## Common Modules

- Account: login, optional registration, current user, password change, admin user list/create/update, role assignment.
- Resource: neutral reusable entity with category, status, quantities, image, CRUD, search.
- Booking: create, own list, all list, approve/reject/cancel, simple conflict validation.
- Order: demo local order and simulated payment status.
- Rental: resource-based rental lifecycle.
- Wallet: balance and ledger mutations through service methods.
- Forum: posts, comments/replies, likes, moderation.
- Feedback: user submission and staff/admin reply lifecycle.
- Content: announcements and banners.
- Dashboard: reusable count and revenue queries.

## Database Conventions

Use normal relational tables, explicit foreign keys, Flyway migrations, indexed searchable fields, and enum columns for stable status sets. Do not replace real domain entities with generic JSON blobs.

## Frontend Conventions

Routes are split into public/user, admin, and development showcase areas. The default navigation architecture is a clean header with hidden permission-aware mega navigation. A permanent global admin sidebar is no longer the default.

The Golden UI Template System v2 is organized into:

- stable UX foundation components in `frontend/src/components/ui`
- controlled variants and brand profiles in `frontend/src/config/uiProfile.ts`
- tokenized styling in `frontend/src/styles.css`
- visual review route at `/ui-showcase`

Generic table/form patterns remain as reference code, but customer pages should use the shared components and selected variants rather than inventing one-off layouts.

## Media

The template includes a reusable `MediaAsset` model and `/api/media` endpoints for metadata-backed uploads, owner/slot association, ordering, cover selection, and deletion. Files continue to persist through the Docker uploads volume.

## Docker

The customer deployment path does not require Java, Maven, Node, or MySQL on the host. Docker builds both backend and frontend images and persists database/uploads through named volumes.
