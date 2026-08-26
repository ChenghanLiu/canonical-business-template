# Executive Dashboard Charts V1

Canonical Executive charts are real analytics surfaces, not decorative sample data.

## Runtime Path

- Backend aggregation: `backend/src/main/java/com/example/ops/model/DashboardAnalyticsRuntime.java`
- Repository aggregation queries: `backend/src/main/java/com/example/ops/model/Repositories.java`
- Existing dashboard API: `GET /api/admin/dashboard`
- Frontend renderer: `frontend/src/components/dashboard/DashboardChart.vue`
- Dashboard composition: `frontend/src/views/admin/DashboardView.vue`
- UI DNA section registry: `frontend/src/config/uiDna.ts`

The dashboard API returns `data.analytics.charts`. The frontend must render those DTOs directly. Customer-visible Vue files must not contain hard-coded chart datasets.

## Chart DTO

`DashboardChartView` contains:

- `key`
- `sectionType`: `TREND_CHART`, `COMPARISON_CHART`, or `DISTRIBUTION_CHART`
- `visualType`: currently `LINE`, `BAR`, or `DOUGHNUT`
- `metric`: controlled vocabulary such as `COUNT_OVER_TIME`, `AMOUNT_OVER_TIME`, `STATUS_DISTRIBUTION`, or `CATEGORY_COMPARISON`
- `source`: module/business source such as `ORDER`, `RESERVATION`, `TASK`, `CATALOG`, or `REVIEW`
- localized title, description, x-axis, and y-axis keys
- ordered `labels`
- numeric `series`
- distribution/comparison `data` points
- `empty`

Amounts are serialized as `BigDecimal`. Count metrics use numeric values serialized through the same DTO shape.

## Implemented Metrics

- `AMOUNT_OVER_TIME`: order amount by creation date
- `COUNT_OVER_TIME`: reservation or task count by creation date
- `STATUS_DISTRIBUTION`: catalog, order, reservation, task, or review status counts
- `CATEGORY_COMPARISON`: catalog count by category

Trend charts use seven daily buckets, ordered oldest to newest, with missing buckets filled as zero.

## Module Rules

Charts are generated only when the backing module is enabled:

- `order` enables order amount/status analytics
- `reservation` enables reservation count/status analytics
- `task` enables task count/status analytics
- `catalog` enables category comparison and catalog status analytics
- `review` enables review status fallback analytics
- `dashboard` gates `/api/admin/dashboard`

Disabled modules must not trigger aggregation queries or frontend chart slots.

## Authorization

Executive analytics are management/admin surfaces because they are returned only through `/api/admin/dashboard`, guarded by `DASHBOARD_READ`. User/account dashboards must not receive or render management analytics.

## UI DNA

The Executive dashboard section list includes:

- `TREND_CHART`
- `DISTRIBUTION_CHART`
- `COMPARISON_CHART`

Operational, personal workspace, and account center archetypes can keep non-analytics layouts unless explicitly designed otherwise.

## Regression Contract

Required coverage:

- trend aggregation uses real database rows
- buckets are ordered
- missing buckets remain zero
- status distribution counts match repository grouping
- disabled modules exclude analytics
- unauthorized roles cannot access management analytics
- admin/management roles can access analytics
- amount trends preserve `BigDecimal` values
- empty datasets are safe
- existing tests remain green

## Conversion Rule

For customer conversions, translate chart titles and choose module-relevant metrics, but keep the contract:

DB rows -> repository aggregation -> dashboard DTO -> reusable chart component -> browser-rendered chart.

Hard-coded customer-visible frontend chart datasets are not allowed.
