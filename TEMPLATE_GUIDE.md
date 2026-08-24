# Template Adaptation Guide

Use this workflow when turning the template into a customer project:

1. Read customer requirements and identify core workflows.
2. Determine enabled roles.
3. Rename or add role seeds in Flyway migrations.
4. Determine enabled modules: registration, wallet, forum, feedback, rental, booking, banners.
5. Define customer entities.
6. Define entity relationships and ownership rules.
7. Replace or extend reference domain entities.
8. Update DTOs, validation, services, and controllers.
9. Update migrations and demo seed data.
10. Update frontend forms, tables, details, filters, and menu labels.
11. Update permissions and role-permission mappings.
12. Select a UI profile in `frontend/src/config/uiProfile.ts`.
13. Choose existing home/list/detail/dashboard/user-center variants before creating new layouts.
14. Update branding, copy, placeholders, and customer media.
15. Run backend tests.
16. Run frontend build.
17. Run Docker smoke test.
18. Complete visual, navigation, role journey, media, and persistence QA.

## Disabling Modules

- Registration: set `REGISTRATION_ENABLED=false`.
- Wallet: remove wallet routes/views, `WalletController`, wallet entities/repos, wallet migrations/seeds, and `WALLET_USE`.
- Forum: remove forum routes/views, forum controller/entities/repos, and forum permissions.
- Feedback: remove feedback routes/views, feedback controller/entity/repo, and feedback permissions.
- Rental: remove rental routes/views, rental controller/entity/repo, and rental permissions.
- Booking: remove booking routes/views, booking controller/entity/repo, and booking permissions.
- Banners: remove banner routes/views, banner entity/repo, and `BANNER_MANAGE`.

## Customer Conversion Boundary

Normally preserve:

- authentication infrastructure
- JWT issue/validation flow
- database-backed RBAC mechanism
- global exception handling
- Flyway migration convention
- Docker Compose topology
- local upload infrastructure
- frontend route guards
- Golden UI Template System v2 foundation
- tokenized styling and brand preset mechanism
- hidden mega navigation architecture unless a customer explicitly needs another variant
- shared loading/error/empty/media behavior
- MediaAsset owner/slot binding pattern for business images

Normally modify:

- domain entities
- entity fields and relationships
- role seed names and role-permission assignments
- customer workflow rules
- forms, tables, filters, and detail pages
- dashboard/statistics queries
- branding in `frontend/src/appMeta.ts` and `frontend/src/config/uiProfile.ts`
- enabled modules

## Product QA Gate

A build passing is not sufficient. A customer system is ready only when all of these pass:

- requirements coverage
- backend tests
- frontend build
- Docker deployment
- RBAC verification
- business workflow verification
- API smoke testing
- visual QA
- navigation QA
- role journey QA
- media QA
- persistence QA

Use `VISUAL_QA_CHECKLIST.md` as the visual delivery gate.

## Golden Master Integration Gate

Before using this repository as a customer conversion base, verify `GOLDEN_MASTER_FEATURE_MATRIX.md` and `GOLDEN_MASTER_ROLE_JOURNEYS.md`. The normal application must remain API-connected and visually consistent with the UI system; `/ui-showcase` is not a substitute for real page QA.

## Business Media Pattern

Use `EntityMediaEditor` and `MediaAsset.ownerType + ownerId + slotName` for new entity imagery. Normal forms should expose upload/preview/remove/reorder controls, not raw URL fields. Single-image slots include `RESOURCE/COVER`, `BANNER/IMAGE`, `ANNOUNCEMENT/COVER`, and `USER/AVATAR`; multiple ordered slots include `RESOURCE/GALLERY`, `FORUM_POST/ATTACHMENT`, and `FEEDBACK/ATTACHMENT`.

## Mandatory Entity Synchronization Checklist

When changing or replacing an entity, update all of these in the same pass:

- JPA entity
- Flyway migration
- seed/demo data
- repository
- service methods and transaction boundaries
- controller endpoints
- request/response DTOs
- validation rules
- permissions and role-permission mappings
- frontend type shape
- API calls
- forms
- tables/lists
- detail views
- filters/search
- tests

## Reference Entity Patterns

The template demonstrates:

- Simple entity: `Announcement`, `Banner`.
- Many-to-one: `Booking -> User`, `Booking -> ManagedResource`.
- One-to-many: `CustomerOrder -> OrderItem`.
- Many-to-many: `User -> Role`, `Role -> Permission`.
- User-owned resource: `ForumPost`, `Feedback`, `Wallet`.
- Status enum: booking, order, rental, feedback, wallet transaction.
- Unique constraint: username, email, order number, forum like.
- Indexed searchable field: resource name.
