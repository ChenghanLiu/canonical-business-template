# P6 Runtime Validation

Purpose: prove the built system works through tests, package/build, Docker, API smoke, role/browser QA, media render, persistence, auth/session semantics, and charts.

Inputs: customer project source tree, `validation-static.yaml`.

Output: `validation-runtime.yaml`.

Schema: `requirement-workflow/schemas/validation-result.schema.yaml`.

Gates: backend tests pass, backend package passes, frontend builds pass, Docker fresh boot passes, every documented demo account authenticates, role surface matrix passes, `DEAD_SURFACE_COUNT = 0`, media runtime gate passes, chart runtime gate passes, mobile browser QA complete, delivery runtime-required files verified.

Policies: `GOLDEN_MASTER_ROLE_JOURNEYS.md`, `DEMO_MEDIA.md`, `EXECUTIVE_DASHBOARD_CHARTS.md`, `VISUAL_QA_CHECKLIST.md`.

Failure classes: `DOCKER_RUNTIME_FAILURE`, `AUTH_LOGIN_FAILURE`, `DEAD_SURFACE`, `BROKEN_MEDIA_BINDING`, `EXECUTIVE_CHART_MISSING`, `MODULE_RUNTIME_LEAK`, `DELIVERY_RUNTIME_DEPENDENCY_MISSING`.

Handoff: P8 Human Acceptance when passing, or P7 Repair Loop when failures remain.

Delivery responsibility: when delivery staging exists, verify the sanitized copy still preserves runtime/build dependencies.
