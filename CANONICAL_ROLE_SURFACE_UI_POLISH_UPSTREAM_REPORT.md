# Canonical Role Surface + UI Polish Upstream Pass

Target: `/Users/liuchenghan/Desktop/canonical-business-template`

Read-only sources inspected:

- `/Users/liuchenghan/Desktop/mountain-resort-canonical-v3`
- `/Users/liuchenghan/Desktop/comprehensive-operations-template`

No changes were made to North Ridge, Golden Master, or the comprehensive operations reference.

## Backported

- Generic role-surface policy layer: `NO CAPABILITY -> NO SURFACE`.
- Capability-gated navigation, route guards, account/workspace routing, detail transaction forms, forum actions, and dashboard tabs.
- Canonical admin seed no longer grants self-service, wallet, forum-posting, own-review, own-notification, or assigned-worker execution permissions by default.
- UI DNA now includes `MINIMAL` and `SPLIT_MEDIA` auth archetypes plus tokenized listing media ratios.
- Card media ratio, premium-home centering, split-auth, and mobile/single-column layout invariants were added without customer-specific visuals.
- Conversion validator and workflow docs now recognize `DEAD_SURFACE` / `NO CAPABILITY -> NO SURFACE`.

## Not Backported

- North Ridge role names, resort terminology, customer content, visual palette choices, image assets, or role matrices.
- Resort-specific V9 seed behavior.
- Any generated/synthetic demo imagery.

## Regression Coverage

- Added backend regression: admin keeps management/dashboard access but cannot execute self-service or assigned-worker endpoints.
- Existing service/catalog media visibility regressions remain in place and passed:
  - cover replacement preserves resource fields and list/detail visibility
  - null-category catalog rows remain listable unless category filter excludes them
  - demo media seeding preserves catalog visibility and renders local media

## Verification

- `mvn test`: PASS
- `mvn package`: PASS
- `npm run build`: PASS
- `VITE_APP_LOCALE=zh-CN npm run build`: PASS
- `python3 requirement-workflow/tools/localization_scan.py .`: PASS, 0 findings
- `python3 requirement-workflow/tools/demo_media_scan.py --manifest config/demo-media.yaml --root .`: PASS
- Generated/Synthetic Demo Images: 0
- `docker compose up -d --build`: PASS
- Docker runtime: MySQL healthy, backend healthy on `8093`, frontend running on `8094`
- Conversion validator: runs successfully; `deadSurfacePolicy` PASS. Remaining warnings are existing static/manual canonical-template categories.

## Browser QA

Live Docker browser checks passed:

- ADMIN login redirects to `/admin`.
- ADMIN direct `/account` opens Access Denied.
- ADMIN catalog detail hides reservation/order/rental self-service forms.
- USER login redirects to `/account`.
- USER account center renders.
- Public catalog returns seeded catalog records.
- Local auth split-media fixture renders at `/auth/login-hero.jpg`.

Viewport screenshots:

- `/Users/liuchenghan/Desktop/canonical-business-template/reports/browser-qa/home-1440x900.png`
- `/Users/liuchenghan/Desktop/canonical-business-template/reports/browser-qa/catalog-1280x720.png`
- `/Users/liuchenghan/Desktop/canonical-business-template/reports/browser-qa/home-390x844.png`

Screenshots are exact viewport size and nonblank by pixel sampling.
