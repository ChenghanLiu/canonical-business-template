# Canonical Business Template

Reusable full-stack demo-showcase superset for canonical business systems: catalog, reservations, tasks, orders, wallet demo ledger, forum, feedback, announcements, banners, dashboard primitives, JWT auth, media, and database-backed RBAC.

## Quick Start

1. Install Docker and Docker Compose.
2. Copy `.env.example` to `.env`.
3. Optionally edit ports, database password, JWT secret, registration, and timezone.
4. Run:

```bash
docker compose up -d --build
```

5. Open `http://localhost:8094`.

Default demo accounts:

| Role | Username | Password |
| --- | --- | --- |
| ADMIN | `admin` | `admin123` |
| STAFF | `staff` | `staff123` |
| USER | `user` | `user123` |

Change these after first login in real deployments.

## Local Development

Backend:

```bash
cd backend
mvn test
mvn package
```

Frontend:

```bash
cd frontend
npm install
npm run build
```

## Docker Topology

- `mysql`: MySQL 8.4 with persistent `mysql_data` volume and utf8mb4.
- `backend`: Java 21 Spring Boot API. Flyway creates and seeds schema automatically.
- `frontend`: Vue 3 build served by Nginx. Nginx proxies `/api` and `/uploads` to backend and supports SPA refresh routes.
- `uploads`: persistent volume mounted at `/app/uploads`.

## Stable Infrastructure

- JWT login/logout semantics and current-user endpoint.
- Password hashing with BCrypt.
- Database-backed roles, permissions, user-role, and role-permission mapping.
- Unified API response and exception handling.
- Flyway migrations.
- Local filesystem upload service.
- Docker Compose deployment.

## Canonical UI Template System

The frontend now includes a controlled UI production system rather than a single fixed admin look.

- UI profile config: `frontend/src/config/uiProfile.ts`
- Shared components: `frontend/src/components/ui`
- Visual review route: `/ui-showcase`
- System docs: `UI_SYSTEM.md`, `UI_VARIANTS.md`, `MEDIA_GUIDE.md`, `DEMO_MEDIA.md`, `UI_CONVERSION_RULES.md`, `VISUAL_QA_CHECKLIST.md`

The default navigation is a clean header with hidden/overlay mega navigation. A permanent admin sidebar is no longer the default. Future customer conversions should select a profile and reuse existing variants before creating new layouts.

Readiness requires requirements coverage, tests/builds, Docker, RBAC, workflow/API smoke, visual QA, navigation QA, role journey QA, media QA, and persistence QA. A passing build alone is not enough.

## Customer-Modifiable Areas

- Business entities and relationships in `backend/src/main/java/com/example/ops/domain`.
- Reusable reference modules in `backend/src/main/java/com/example/ops/model`.
- Frontend views/types/API clients under `frontend/src`.
- Seed data and permissions in `backend/src/main/resources/db/migration`.
- Branding and enabled modules documented in `TEMPLATE_GUIDE.md`.

## Feature Toggles

`REGISTRATION_ENABLED=false` disables public registration. Other modules are intentionally removable by deleting their routes/controllers/views and associated permissions, rather than through a complex plugin system.
