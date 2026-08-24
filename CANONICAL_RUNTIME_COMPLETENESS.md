# Canonical Runtime Completeness

Runtime hardening pass date: 2026-08-22.

## Implemented In This Pass

- Hardened Review with eligible target options, stricter validation, own update/delete controls, visible/hidden moderation, public review cards, and review media render paths.
- Added a dedicated Review Admin surface with visibility/rating/target filters, moderation actions, and media inspection.
- Added Dashboard runtime composition through `DashboardService` and frontend archetypes for Executive, Operational, Personal Workspace, and Account Center dashboards.
- Added public catalog-detail review presentation with visible-review query and media rendering.
- Split Review and Dashboard service logic into focused runtime files: `ReviewRuntime.java` and `DashboardRuntime.java`.
- Corrected module manifests to match actual entities, permissions, media slots, actions, and acceptance tests more closely.
- Expanded integration tests to 20 tests, including review eligible targets, ownership, media binding, moderation, public visibility, and dashboard payload shape.

## Verified

| Check | Result |
| --- | --- |
| Backend tests/package | `mvn package`: passed; 20 tests, 0 failures |
| Frontend normal build | `npm run build`: passed; existing large chunk warning remains |
| Frontend disabled build | `VITE_DISABLED_MODULES=forum,task,review npm run build`: passed |
| Fresh Docker rebuild | `docker compose down -v && docker compose up -d --build`: MySQL/backend/frontend healthy |
| Fresh Flyway migration | V1-V8 applied on empty MySQL schema |
| API smoke | Config, dashboard, category, catalog, reservation, review, media, task, notification exercised |
| Persistence smoke | Category/catalog/media/reservation/review/task/notification survived restart and down/up without `-v` |
| Docker module config | `DISABLED_MODULES=forum,task,review` produced expected false flags in `/api/config` |
| Browser 1280x720 smoke | Public, catalog detail, dashboard, category, reservation, task, review, notification, account pages rendered with no console errors or horizontal overflow |
| Validator sanity | `validate_conversion.py --project . --docker-ps`: `MANUAL_REVIEW_REQUIRED` |

## Not Yet Complete

- Authenticated disabled-route API status verification was inconclusive due shell/token issues during the smoke loop, though config and unit-level path mapping passed.
- Real mobile 390px visual QA did not complete.
- Aggregation-file architecture debt remains substantial.
- Several admin modules still rely on the generic conditional table page.
