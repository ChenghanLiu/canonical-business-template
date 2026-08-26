# P3 Product Planning

Purpose: define how the product presents itself: locale, terminology, UI DNA, navigation, pages, media, demo data, charts, and role landings.

Inputs: `customer-requirements.yaml`, `canonical-mapping.yaml`, `role-capability-matrix.yaml`.

Output: `product-plan.yaml`.

Schema: `requirement-workflow/schemas/product-plan.schema.yaml`.

Gates: locale defined, terminology complete enough, UI DNA valid, role landings valid, media intensity and opportunities aligned, generated/synthetic images planned as zero, `MEDIA_SEMANTIC_RELEVANCE` review planned, Executive chart sources real when required, disabled modules have no planned surfaces/media/analytics.

Policies: `UI_DNA.md`, `UI_DNA_ACCEPTANCE.md`, `UI_CONVERSION_RULES.md`, `DEMO_MEDIA.md`, `LOCALIZATION_ACCEPTANCE.md`, `EXECUTIVE_DASHBOARD_CHARTS.md`.

Failure classes: `LOW_VISUAL_VARIATION`, `MEDIA_PLAN_INSUFFICIENT`, `MEDIA_UNRESOLVED`, `MEDIA_SEMANTIC_MISMATCH`, `LOCALIZATION_LEAK`, `EXECUTIVE_CHART_MISSING`.

Handoff: P4 Conversion Implementation. P3 must not specify Java classes or database migrations.

Automation: Product Planner V1 is implemented at `requirement-workflow/planner/product_planner.py`. It runs P3 only, writes `product-plan.yaml`, `customer-build-spec.yaml`, `planning-result.yaml`, supports fixture/offline and live-compatible modes, and blocks P4 when P2 did not pass or planning gates fail.
