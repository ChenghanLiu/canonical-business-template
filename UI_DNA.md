# Canonical UI DNA V1

UI DNA separates business capability from product presentation. Canonical modules still decide what the system can do; UI DNA decides how the product presents those same capabilities.

## Runtime Architecture

- Project configuration mirror: `config/ui-dna.yaml`
- Frontend runtime: `frontend/src/config/uiDna.ts`
- Legacy compatibility export: `frontend/src/config/uiProfile.ts`
- Token implementation: `frontend/src/styles.css`
- Runtime application: `frontend/src/App.vue`
- Dev showcase: `/ui-dna-showcase`
- Machine-readable report: `reports/ui-dna/current-ui-dna.json`

The active preset is selected at build time with `VITE_UI_DNA_PRESET`. Unknown presets fall back to `SCIENTIFIC_INSTITUTIONAL`. Invalid homepage section IDs are ignored by the typed section allowlist.

## Four Freedom Layers

- Layer A, design foundation: low freedom. Element Plus controls, shared app header, states, table, filter, pagination, uploader, dialog, badge, and form components remain stable.
- Layer B, archetype selection: medium freedom. Maintained homepage, hero, listing, detail, dashboard, and navigation archetypes are selected by UI DNA.
- Layer C, page composition: medium-high freedom. Homepage sections are selected, ordered, emphasized, and hidden by module availability.
- Layer D, brand/domain expression: high freedom. Palette, personality, media intensity, density, whitespace, radius, elevation, hero treatment, and surface tone are configurable through tokens.

## Palettes

Runtime-complete palettes:

- `SCIENTIFIC_BLUE`
- `INDUSTRIAL_DARK`
- `OUTDOOR_ICE`
- `WARM_LIFESTYLE`
- `PREMIUM_NEUTRAL`
- `HEALTHCARE_CLEAN`

Each palette defines canvas, surface, muted surface, header, header text, primary, primary hover, accent, accent muted, text, muted text, borders, hero background, hero text, selected state, and semantic success/warning/danger/info colors.

## Layout Tokens

Runtime-complete variants:

- Density: `compact`, `medium`, `relaxed`
- Whitespace: `compact`, `medium`, `generous`
- Radius: `small`, `medium`, `large`
- Elevation: `flat`, `subtle`, `elevated`

These map centrally to CSS custom properties including `--ui-canvas`, `--ui-surface`, `--ui-header`, `--ui-primary`, `--ui-accent`, `--ui-radius-card`, `--ui-shadow-card`, `--ui-section-gap`, and `--ui-content-width`.

## Archetypes

Homepage archetypes, runtime-complete:

- `INSTITUTIONAL`
- `MARKETPLACE`
- `PREMIUM_VISUAL`
- `SERVICE_FIRST`
- `EDITORIAL`

Hero variants, runtime-complete:

- `FULL_BLEED_MEDIA`
- `SPLIT_MEDIA`
- `SEARCH_HERO`
- `SERVICE_HERO`
- `EDITORIAL_HERO`
- `MINIMAL_HERO`

Listing archetypes, runtime-complete:

- `VISUAL_GRID`
- `SEARCH_DIRECTORY`
- `DENSE_LIST`
- `CATEGORY_EXPLORER`
- `SPLIT_LIST_DETAIL`
- `EDITORIAL_CARDS` is reserved in the type system and documented as partial until a page uses it.

Detail archetypes, runtime-complete:

- `TECHNICAL_DETAIL`
- `PRODUCT_DETAIL`
- `SERVICE_DETAIL`
- `GALLERY_FIRST`

Dashboard archetypes, runtime-complete:

- `EXECUTIVE`
- `OPERATIONAL`
- `PERSONAL_WORKSPACE`
- `ACCOUNT_CENTER`

Navigation variants, runtime-complete:

- `STANDARD_HEADER`
- `DARK_HEADER`
- `TRANSPARENT_HERO_HEADER`
- `COMPACT_APP_HEADER`

## Maintained Homepage Sections

Runtime-complete section IDs:

- `FEATURED_CATALOG`
- `CATEGORY_EXPLORER`
- `ANNOUNCEMENT_STRIP`
- `EDITORIAL_FEATURE`
- `MEDIA_FEATURE`
- `QUICK_ACTIONS`
- `TRUST_SIGNALS`
- `HOW_IT_WORKS`
- `POPULAR_ITEMS`
- `RECENT_ITEMS`
- `FEATURED_LOCATIONS`
- `CAPABILITY_GRID`
- `STATS_BAND`
- `CTA_BAND`
- `SEARCH_DISCOVERY`
- `CATALOG_DISCOVERY`
- `ANNOUNCEMENTS`

Sections are maintained components inside the existing homepage view, not arbitrary low-code insertions. Sections disappear when their backing module is disabled.

## Dashboard Sections

Runtime-complete dashboard section IDs:

- `KPI_STRIP`
- `TREND_CHART`
- `COMPARISON_CHART`
- `DISTRIBUTION_CHART`
- `ACTION_QUEUE`
- `ATTENTION_REQUIRED`
- `ACTIVITY_TIMELINE`
- `QUICK_ACTIONS`
- `STATUS_DISTRIBUTION`
- `WORKLOAD_PANEL`
- `SCHEDULE_PANEL`
- `RECENT_ITEMS`
- `NOTIFICATION_FEED`
- `PROGRESS_OVERVIEW`

Executive chart sections must be backed by real dashboard analytics DTOs from the backend. Customer-visible frontend components may transform DTOs for Chart.js, but must not define hard-coded chart datasets. See `EXECUTIVE_DASHBOARD_CHARTS.md`.

## Presets

- `SCIENTIFIC_INSTITUTIONAL`: scientific/institutional, split-media institutional homepage, search directory catalog, technical detail, executive admin dashboard.
- `INDUSTRIAL_SERVICE`: industrial/service-oriented, service hero, category explorer catalog, service detail, operational admin dashboard.
- `OUTDOOR_PREMIUM`: outdoor/premium, full-bleed visual homepage, visual grid catalog, gallery-first detail, high media.
- `WARM_MARKETPLACE`: warm marketplace, search hero, visual grid catalog, product detail, relaxed rounded surfaces.

Auth presentation supports `MINIMAL` and `SPLIT_MEDIA`. Split-media auth must use local verified media or a conversion-supplied asset, never a remote hotlink or generated placeholder passed off as customer media.

Listing media ratio is tokenized through UI DNA and rendered via stable card/media dimensions so catalog cards do not resize, crop unpredictably, or drift off-center across presets.

## Data And Safety

UI DNA does not create new business modules and does not change authorization. Home, listing, detail, and dashboard pages keep their existing API calls and route guards. UI DNA only changes presentation, section inclusion, data fetch volume for excluded sections, and tokenized visual treatment.

## LOW_VISUAL_VARIATION

`visualVariationRisk()` returns `LOW_VISUAL_VARIATION` when a customer conversion inherits most canonical defaults without meaningful product reason. This is a warning, not a demand for randomness. Similarity is acceptable when the customer domain genuinely needs institutional canonical presentation.

## Conversion Agent Guidance

Select UI DNA from the customer audience, domain, media availability, interaction model, information density, brand tone, public-vs-operational posture, and role structure.

- Laboratory: scientific/institutional, `SEARCH_DIRECTORY`, `TECHNICAL_DETAIL`, medium media.
- Auto service: industrial/service-oriented, `SERVICE_FIRST`, `CATEGORY_EXPLORER`, `SERVICE_DETAIL`.
- Ski or travel: outdoor/premium, `PREMIUM_VISUAL`, `VISUAL_GRID`, `GALLERY_FIRST`, very-high media.
- Marketplace: warm/professional, `MARKETPLACE`, `VISUAL_GRID`, `PRODUCT_DETAIL`.

Customer-specific frontend code should only be needed for genuinely new domain workflows, custom visual assets, or specialized page sections outside the maintained section library.
