# Source Evidence Index

Line anchors and hashes are captured in source-evidence.json.

## frontend/src/config/uiDna.ts
- [Line 1](/Users/liuchenghan/Developer/canonical-business-template-blackbox/frontend/src/config/uiDna.ts:1): `export type PaletteName = 'SCIENTIFIC_BLUE' | 'INDUSTRIAL_DARK' | 'OUTDOOR_ICE' | 'WARM_LIFESTYLE' | 'PREMIUM_NEUTRAL' | 'HEALTHCARE_CLEAN'`
- [Line 2](/Users/liuchenghan/Developer/canonical-business-template-blackbox/frontend/src/config/uiDna.ts:2): `export type Personality = 'scientific' | 'institutional' | 'technical' | 'industrial' | 'outdoor' | 'premium' | 'warm' | 'editorial' | 'minimal' | 'professional' | 'service-oriented'`
- [Line 3](/Users/liuchenghan/Developer/canonical-business-template-blackbox/frontend/src/config/uiDna.ts:3): `export type Density = 'compact' | 'medium' | 'relaxed'`
- [Line 4](/Users/liuchenghan/Developer/canonical-business-template-blackbox/frontend/src/config/uiDna.ts:4): `export type Whitespace = 'compact' | 'medium' | 'generous'`
- [Line 5](/Users/liuchenghan/Developer/canonical-business-template-blackbox/frontend/src/config/uiDna.ts:5): `export type Radius = 'small' | 'medium' | 'large'`
- [Line 6](/Users/liuchenghan/Developer/canonical-business-template-blackbox/frontend/src/config/uiDna.ts:6): `export type Elevation = 'flat' | 'subtle' | 'elevated'`
- [Line 7](/Users/liuchenghan/Developer/canonical-business-template-blackbox/frontend/src/config/uiDna.ts:7): `export type HomepageArchetype = 'INSTITUTIONAL' | 'MARKETPLACE' | 'PREMIUM_VISUAL' | 'SERVICE_FIRST' | 'EDITORIAL'`
- [Line 8](/Users/liuchenghan/Developer/canonical-business-template-blackbox/frontend/src/config/uiDna.ts:8): `export type HeroVariant = 'FULL_BLEED_MEDIA' | 'SPLIT_MEDIA' | 'SEARCH_HERO' | 'SERVICE_HERO' | 'EDITORIAL_HERO' | 'MINIMAL_HERO'`
- [Line 9](/Users/liuchenghan/Developer/canonical-business-template-blackbox/frontend/src/config/uiDna.ts:9): `export type HomepageSectionId = 'FEATURED_CATALOG' | 'CATEGORY_EXPLORER' | 'ANNOUNCEMENT_STRIP' | 'EDITORIAL_FEATURE' | 'MEDIA_FEATURE' | 'QUICK_ACTIONS' | 'TRUST_SIGNALS' | 'HOW_IT_WORKS' | 'POPULAR_ITEMS' | 'RECENT_ITEMS' | 'FEATURED_LOCATIONS' | 'CAPABILITY_GRID' | 'STATS_BAND' | 'CTA_BAND' | 'SEARCH_DISCOVERY' | 'CATALOG_DISCOVERY' | 'ANNOUNCEMENTS'`
- [Line 10](/Users/liuchenghan/Developer/canonical-business-template-blackbox/frontend/src/config/uiDna.ts:10): `export type ListingArchetype = 'VISUAL_GRID' | 'SEARCH_DIRECTORY' | 'DENSE_LIST' | 'CATEGORY_EXPLORER' | 'SPLIT_LIST_DETAIL' | 'EDITORIAL_CARDS'`
- [Line 11](/Users/liuchenghan/Developer/canonical-business-template-blackbox/frontend/src/config/uiDna.ts:11): `export type DetailArchetype = 'TECHNICAL_DETAIL' | 'PRODUCT_DETAIL' | 'SERVICE_DETAIL' | 'GALLERY_FIRST'`
- [Line 12](/Users/liuchenghan/Developer/canonical-business-template-blackbox/frontend/src/config/uiDna.ts:12): `export type DashboardArchetype = 'EXECUTIVE' | 'OPERATIONAL' | 'PERSONAL_WORKSPACE' | 'ACCOUNT_CENTER'`
- [Line 13](/Users/liuchenghan/Developer/canonical-business-template-blackbox/frontend/src/config/uiDna.ts:13): `export type DashboardSectionId = 'KPI_STRIP' | 'TREND_CHART' | 'COMPARISON_CHART' | 'DISTRIBUTION_CHART' | 'ACTION_QUEUE' | 'ATTENTION_REQUIRED' | 'ACTIVITY_TIMELINE' | 'QUICK_ACTIONS' | 'STATUS_DISTRIBUTION' | 'WORKLOAD_PANEL' | 'SCHEDULE_PANEL' | 'RECENT_ITEMS' | 'NOTIFICATION_FEED' | 'PROGRESS_OVERVIEW'`
- [Line 14](/Users/liuchenghan/Developer/canonical-business-template-blackbox/frontend/src/config/uiDna.ts:14): `export type NavigationStyle = 'STANDARD_HEADER' | 'DARK_HEADER' | 'TRANSPARENT_HERO_HEADER' | 'COMPACT_APP_HEADER'`
- [Line 15](/Users/liuchenghan/Developer/canonical-business-template-blackbox/frontend/src/config/uiDna.ts:15): `export type NavigationTone = 'light' | 'dark' | 'transparent'`
- [Line 16](/Users/liuchenghan/Developer/canonical-business-template-blackbox/frontend/src/config/uiDna.ts:16): `export type MediaIntensity = 'none' | 'low' | 'medium' | 'high' | 'very-high'`
- [Line 17](/Users/liuchenghan/Developer/canonical-business-template-blackbox/frontend/src/config/uiDna.ts:17): `export type AuthArchetype = 'MINIMAL' | 'SPLIT_MEDIA'`
- [Line 18](/Users/liuchenghan/Developer/canonical-business-template-blackbox/frontend/src/config/uiDna.ts:18): `export type ListingMediaRatio = '1 / 1' | '4 / 3' | '3 / 2' | '16 / 10'`
- [Line 19](/Users/liuchenghan/Developer/canonical-business-template-blackbox/frontend/src/config/uiDna.ts:19): `export type PresetName = 'SCIENTIFIC_INSTITUTIONAL' | 'INDUSTRIAL_SERVICE' | 'OUTDOOR_PREMIUM' | 'WARM_MARKETPLACE'`
- [Line 21](/Users/liuchenghan/Developer/canonical-business-template-blackbox/frontend/src/config/uiDna.ts:21): `export type Palette = {`
- [Line 44](/Users/liuchenghan/Developer/canonical-business-template-blackbox/frontend/src/config/uiDna.ts:44): `export type UiDna = {`
- [Line 115](/Users/liuchenghan/Developer/canonical-business-template-blackbox/frontend/src/config/uiDna.ts:115): `export const uiDnaPresets: Record<PresetName, UiDna> = {`
- [Line 176](/Users/liuchenghan/Developer/canonical-business-template-blackbox/frontend/src/config/uiDna.ts:176): `function normalizePreset(value: unknown): PresetName {`
- [Line 178](/Users/liuchenghan/Developer/canonical-business-template-blackbox/frontend/src/config/uiDna.ts:178): `return key in uiDnaPresets ? key as PresetName : fallbackPreset`
- [Line 183](/Users/liuchenghan/Developer/canonical-business-template-blackbox/frontend/src/config/uiDna.ts:183): `return filtered.length ? filtered : uiDnaPresets[fallbackPreset].homepage.sections`
- [Line 187](/Users/liuchenghan/Developer/canonical-business-template-blackbox/frontend/src/config/uiDna.ts:187): `const preset = normalizePreset(import.meta.env.VITE_UI_DNA_PRESET)`
- [Line 188](/Users/liuchenghan/Developer/canonical-business-template-blackbox/frontend/src/config/uiDna.ts:188): `const dna = uiDnaPresets[preset]`
- [Line 192](/Users/liuchenghan/Developer/canonical-business-template-blackbox/frontend/src/config/uiDna.ts:192): `export function applyUiDna(dna: UiDna) {`
- [Line 215](/Users/liuchenghan/Developer/canonical-business-template-blackbox/frontend/src/config/uiDna.ts:215): `export function visualVariationRisk(dna: UiDna) {`
- [Line 216](/Users/liuchenghan/Developer/canonical-business-template-blackbox/frontend/src/config/uiDna.ts:216): `const base = uiDnaPresets[fallbackPreset]`
- [Line 246](/Users/liuchenghan/Developer/canonical-business-template-blackbox/frontend/src/config/uiDna.ts:246): `visualVariation: visualVariationRisk(activeUiDna)`
- [Line 249](/Users/liuchenghan/Developer/canonical-business-template-blackbox/frontend/src/config/uiDna.ts:249): `export type BrandPreset = PaletteName`
- [Line 250](/Users/liuchenghan/Developer/canonical-business-template-blackbox/frontend/src/config/uiDna.ts:250): `export type HomeVariant = HomepageArchetype`
- [Line 251](/Users/liuchenghan/Developer/canonical-business-template-blackbox/frontend/src/config/uiDna.ts:251): `export type ListingVariant = ListingArchetype`
- [Line 252](/Users/liuchenghan/Developer/canonical-business-template-blackbox/frontend/src/config/uiDna.ts:252): `export type DetailVariant = DetailArchetype`
- [Line 253](/Users/liuchenghan/Developer/canonical-business-template-blackbox/frontend/src/config/uiDna.ts:253): `export type DashboardVariant = DashboardArchetype`
- [Line 254](/Users/liuchenghan/Developer/canonical-business-template-blackbox/frontend/src/config/uiDna.ts:254): `export type UserCenterVariant = 'ACCOUNT_CENTER'`
- [Line 255](/Users/liuchenghan/Developer/canonical-business-template-blackbox/frontend/src/config/uiDna.ts:255): `export type UiProfile = UiDna`
- [Line 256](/Users/liuchenghan/Developer/canonical-business-template-blackbox/frontend/src/config/uiDna.ts:256): `export const uiProfiles = uiDnaPresets`
- [Line 258](/Users/liuchenghan/Developer/canonical-business-template-blackbox/frontend/src/config/uiDna.ts:258): `export const applyUiProfile = applyUiDna`

## frontend/src/styles.css
- [Line 66](/Users/liuchenghan/Developer/canonical-business-template-blackbox/frontend/src/styles.css:66): `:root[data-palette="INDUSTRIAL_DARK"] {`
- [Line 69](/Users/liuchenghan/Developer/canonical-business-template-blackbox/frontend/src/styles.css:69): `:root[data-palette="OUTDOOR_ICE"] {`
- [Line 72](/Users/liuchenghan/Developer/canonical-business-template-blackbox/frontend/src/styles.css:72): `:root[data-palette="WARM_LIFESTYLE"] {`
- [Line 75](/Users/liuchenghan/Developer/canonical-business-template-blackbox/frontend/src/styles.css:75): `:root[data-palette="PREMIUM_NEUTRAL"] {`
- [Line 78](/Users/liuchenghan/Developer/canonical-business-template-blackbox/frontend/src/styles.css:78): `:root[data-palette="HEALTHCARE_CLEAN"] {`
- [Line 82](/Users/liuchenghan/Developer/canonical-business-template-blackbox/frontend/src/styles.css:82): `:root[data-density="compact"] {`
- [Line 88](/Users/liuchenghan/Developer/canonical-business-template-blackbox/frontend/src/styles.css:88): `:root[data-density="relaxed"] { --font-body: 400 17px/1.68 Inter, ui-sans-serif, system-ui, sans-serif; }`
- [Line 89](/Users/liuchenghan/Developer/canonical-business-template-blackbox/frontend/src/styles.css:89): `:root[data-whitespace="compact"] { --ui-section-gap: clamp(18px, 3vw, 42px); --page-padding: clamp(14px, 3vw, 34px); }`
- [Line 90](/Users/liuchenghan/Developer/canonical-business-template-blackbox/frontend/src/styles.css:90): `:root[data-whitespace="generous"] { --ui-section-gap: clamp(42px, 7vw, 92px); --ui-content-width: 1240px; }`
- [Line 96](/Users/liuchenghan/Developer/canonical-business-template-blackbox/frontend/src/styles.css:96): `:root[data-brand="professional"] { --color-primary: #2454a6; --color-secondary: #1d2939; --color-accent: #64748b; --color-page: #f5f7fa; --color-subtle: #eef2f7; --radius-card: 8px; }`
- [Line 97](/Users/liuchenghan/Developer/canonical-business-template-blackbox/frontend/src/styles.css:97): `:root[data-brand="outdoor"] { --color-primary: #0f766e; --color-secondary: #1f3a2e; --color-accent: #f59e0b; --color-page: #f3f7f4; --color-subtle: #e2efe8; --radius-card: 16px; }`
- [Line 98](/Users/liuchenghan/Developer/canonical-business-template-blackbox/frontend/src/styles.css:98): `:root[data-brand="warm"] { --color-primary: #d97746; --color-secondary: #5c4033; --color-accent: #db6d8f; --color-page: #fff7f1; --color-subtle: #fee8d6; --radius-card: 20px; }`
- [Line 99](/Users/liuchenghan/Developer/canonical-business-template-blackbox/frontend/src/styles.css:99): `:root[data-brand="natural"] { --color-primary: #52734d; --color-secondary: #314128; --color-accent: #9a7b4f; --color-page: #f6f7ef; --color-subtle: #e9ecd9; --radius-card: 12px; }`
- [Line 100](/Users/liuchenghan/Developer/canonical-business-template-blackbox/frontend/src/styles.css:100): `:root[data-brand="premium"] { --color-primary: #7f1d3a; --color-secondary: #191315; --color-accent: #b08d57; --color-page: #f7f3ee; --color-subtle: #e8ded2; --radius-card: 6px; }`
- [Line 101](/Users/liuchenghan/Developer/canonical-business-template-blackbox/frontend/src/styles.css:101): `:root[data-brand="minimal"] { --color-primary: #111827; --color-secondary: #374151; --color-accent: #06b6d4; --color-page: #f8fafc; --color-subtle: #eef2f7; --radius-card: 10px; }`
- [Line 118](/Users/liuchenghan/Developer/canonical-business-template-blackbox/frontend/src/styles.css:118): `:root[data-nav="DARK_HEADER"] .app-header, :root[data-nav-tone="dark"] .app-header {`
- [Line 123](/Users/liuchenghan/Developer/canonical-business-template-blackbox/frontend/src/styles.css:123): `:root[data-nav="TRANSPARENT_HERO_HEADER"] .app-header {`
- [Line 128](/Users/liuchenghan/Developer/canonical-business-template-blackbox/frontend/src/styles.css:128): `:root[data-nav="COMPACT_APP_HEADER"] .app-header { min-height: 58px; padding-block: 8px; }`
- [Line 129](/Users/liuchenghan/Developer/canonical-business-template-blackbox/frontend/src/styles.css:129): `:root[data-nav-tone="dark"] .app-identity small, :root[data-nav="DARK_HEADER"] .app-identity small, :root[data-nav="TRANSPARENT_HERO_HEADER"] .app-identity small { color: color-mix(in srgb, var(--ui-header-text), transparent 26%); }`
- [Line 168](/Users/liuchenghan/Developer/canonical-business-template-blackbox/frontend/src/styles.css:168): `.hero-section--visual { background: linear-gradient(135deg, color-mix(in srgb, var(--color-primary), white 80%), var(--color-surface)); }`
- [Line 169](/Users/liuchenghan/Developer/canonical-business-template-blackbox/frontend/src/styles.css:169): `.hero-section--portal { grid-template-columns: 1fr; }`
- [Line 217](/Users/liuchenghan/Developer/canonical-business-template-blackbox/frontend/src/styles.css:217): `.hero-section--FULL_BLEED_MEDIA { grid-template-columns: 1fr; min-height: clamp(390px, 72vh, 680px); align-items: end; color: var(--ui-header-text); background:`
- [Line 221](/Users/liuchenghan/Developer/canonical-business-template-blackbox/frontend/src/styles.css:221): `.hero-section--FULL_BLEED_MEDIA .placeholder, .hero-section--FULL_BLEED_MEDIA img { min-height: 320px; }`
- [Line 222](/Users/liuchenghan/Developer/canonical-business-template-blackbox/frontend/src/styles.css:222): `.hero-section--SEARCH_HERO { grid-template-columns: 1fr; text-align: center; }`
- [Line 223](/Users/liuchenghan/Developer/canonical-business-template-blackbox/frontend/src/styles.css:223): `.hero-section--SERVICE_HERO { grid-template-columns: .82fr 1.18fr; border-left: 8px solid var(--ui-primary); }`
- [Line 224](/Users/liuchenghan/Developer/canonical-business-template-blackbox/frontend/src/styles.css:224): `.hero-section--EDITORIAL_HERO { grid-template-columns: .9fr 1.1fr; background: linear-gradient(90deg, var(--ui-surface), var(--ui-hero-bg)); }`
- [Line 225](/Users/liuchenghan/Developer/canonical-business-template-blackbox/frontend/src/styles.css:225): `.hero-section--MINIMAL_HERO { grid-template-columns: 1fr; padding-block: clamp(24px, 4vw, 42px); box-shadow: none; border: 1px solid var(--ui-border); }`
- [Line 226](/Users/liuchenghan/Developer/canonical-business-template-blackbox/frontend/src/styles.css:226): `.hero-section--SPLIT_MEDIA { grid-template-columns: 1.05fr .95fr; }`
- [Line 233](/Users/liuchenghan/Developer/canonical-business-template-blackbox/frontend/src/styles.css:233): `.listing-shell--VISUAL_GRID .entity-grid { grid-template-columns: repeat(auto-fit, minmax(270px, 1fr)); }`
- [Line 234](/Users/liuchenghan/Developer/canonical-business-template-blackbox/frontend/src/styles.css:234): `.listing-shell--VISUAL_GRID .entity-card .placeholder, .listing-shell--VISUAL_GRID .entity-card img { aspect-ratio: var(--listing-media-ratio); }`
- [Line 235](/Users/liuchenghan/Developer/canonical-business-template-blackbox/frontend/src/styles.css:235): `.listing-shell--SEARCH_DIRECTORY .entity-grid { grid-template-columns: 1fr; }`
- [Line 236](/Users/liuchenghan/Developer/canonical-business-template-blackbox/frontend/src/styles.css:236): `.listing-shell--SEARCH_DIRECTORY .entity-card { display: grid; grid-template-columns: minmax(180px, 260px) 1fr; }`
- [Line 237](/Users/liuchenghan/Developer/canonical-business-template-blackbox/frontend/src/styles.css:237): `.listing-shell--DENSE_LIST .entity-grid { grid-template-columns: 1fr; gap: 8px; }`
- [Line 238](/Users/liuchenghan/Developer/canonical-business-template-blackbox/frontend/src/styles.css:238): `.listing-shell--DENSE_LIST .entity-card { display: grid; grid-template-columns: 120px 1fr; border-radius: var(--radius-md); }`
- [Line 239](/Users/liuchenghan/Developer/canonical-business-template-blackbox/frontend/src/styles.css:239): `.listing-shell--DENSE_LIST .entity-card__body { padding: 12px; gap: 6px; }`
- [Line 240](/Users/liuchenghan/Developer/canonical-business-template-blackbox/frontend/src/styles.css:240): `.listing-shell--CATEGORY_EXPLORER { grid-template-columns: minmax(190px, 260px) 1fr; align-items: start; }`
- [Line 243](/Users/liuchenghan/Developer/canonical-business-template-blackbox/frontend/src/styles.css:243): `.listing-shell--SPLIT_LIST_DETAIL { grid-template-columns: minmax(280px, 430px) 1fr; align-items: start; }`
- [Line 246](/Users/liuchenghan/Developer/canonical-business-template-blackbox/frontend/src/styles.css:246): `.detail-shell--TECHNICAL_DETAIL .detail-grid { grid-template-columns: minmax(260px, 440px) 1fr; }`
- [Line 247](/Users/liuchenghan/Developer/canonical-business-template-blackbox/frontend/src/styles.css:247): `.detail-shell--PRODUCT_DETAIL .detail-grid { grid-template-columns: minmax(340px, .95fr) 1.05fr; }`
- [Line 248](/Users/liuchenghan/Developer/canonical-business-template-blackbox/frontend/src/styles.css:248): `.detail-shell--SERVICE_DETAIL .detail-grid { grid-template-columns: 1fr minmax(280px, 380px); }`
- [Line 249](/Users/liuchenghan/Developer/canonical-business-template-blackbox/frontend/src/styles.css:249): `.detail-shell--SERVICE_DETAIL .form-section { border-style: solid; border-left: 6px solid var(--ui-primary); }`
- [Line 250](/Users/liuchenghan/Developer/canonical-business-template-blackbox/frontend/src/styles.css:250): `.detail-shell--GALLERY_FIRST .detail-grid { grid-template-columns: 1fr; }`
- [Line 251](/Users/liuchenghan/Developer/canonical-business-template-blackbox/frontend/src/styles.css:251): `.detail-shell--GALLERY_FIRST .detail-image, .detail-shell--GALLERY_FIRST .placeholder--venue { max-height: 560px; object-fit: cover; }`
- [Line 253](/Users/liuchenghan/Developer/canonical-business-template-blackbox/frontend/src/styles.css:253): `.dashboard-shell--EXECUTIVE .metric-grid { grid-template-columns: repeat(4, minmax(0, 1fr)); }`
- [Line 256](/Users/liuchenghan/Developer/canonical-business-template-blackbox/frontend/src/styles.css:256): `.dashboard-shell--OPERATIONAL { grid-template-columns: minmax(0, 1.15fr) minmax(min(320px, 100%), .85fr); align-items: start; }`
- [Line 257](/Users/liuchenghan/Developer/canonical-business-template-blackbox/frontend/src/styles.css:257): `.dashboard-shell--PERSONAL_WORKSPACE .dashboard-grid { grid-template-columns: minmax(0, .8fr) minmax(0, 1.2fr); }`
- [Line 258](/Users/liuchenghan/Developer/canonical-business-template-blackbox/frontend/src/styles.css:258): `.dashboard-shell--ACCOUNT_CENTER .dashboard-grid { grid-template-columns: minmax(min(260px, 100%), .7fr) minmax(0, 1.3fr); }`
- [Line 344](/Users/liuchenghan/Developer/canonical-business-template-blackbox/frontend/src/styles.css:344): `@media (max-width: 860px) {`
- [Line 350](/Users/liuchenghan/Developer/canonical-business-template-blackbox/frontend/src/styles.css:350): `.mega-grid, .hero-section, .workflow-detail, .entity-card--data_list, .demo-form, .dashboard-grid, .dashboard-chart-grid, .admin-split, .toolbar-panel, .capability-grid, .stats-band, .login-page--split, .listing-shell--CATEGORY_EXPLORER, .listing-shell--SPLIT_LIST_DETAIL, .listing-shell--SEARCH_DIRECTORY .entity-card, .listing-shell--DENSE_LIST .entity-card, .detail-shell--TECHNICAL_DETAIL .detail-grid, .detail-shell--PRODUCT_DETAIL .detail-grid, .detail-shell--SERVICE_DETAIL .detail-grid, .dashboard-shell--OPERATIONAL, .dashboard-shell--PERSONAL_WORKSPACE .dashboard-grid, .dashboard-shell--ACCOUNT_CENTER .dashboard-grid { grid-template-columns: 1fr; }`
- [Line 354](/Users/liuchenghan/Developer/canonical-business-template-blackbox/frontend/src/styles.css:354): `.dashboard-shell--EXECUTIVE .metric-grid { grid-template-columns: repeat(auto-fit, minmax(min(190px, 100%), 1fr)); }`
- [Line 360](/Users/liuchenghan/Developer/canonical-business-template-blackbox/frontend/src/styles.css:360): `.hero-section--FULL_BLEED_MEDIA { min-height: 520px; }`
- [Line 362](/Users/liuchenghan/Developer/canonical-business-template-blackbox/frontend/src/styles.css:362): `@media (max-width: 520px) {`

## frontend/src/views/HomeView.vue
- [Line 32](/Users/liuchenghan/Developer/canonical-business-template-blackbox/frontend/src/views/HomeView.vue:32): `const sections = computed(() => dna.homepage.sections.filter((section) => {`
- [Line 37](/Users/liuchenghan/Developer/canonical-business-template-blackbox/frontend/src/views/HomeView.vue:37): `const needsCatalog = computed(() => sections.value.some((section) => ['FEATURED_CATALOG', 'CATEGORY_EXPLORER', 'POPULAR_ITEMS', 'RECENT_ITEMS', 'CATALOG_DISCOVERY', 'SEARCH_DISCOVERY'].includes(section)))`
- [Line 78](/Users/liuchenghan/Developer/canonical-business-template-blackbox/frontend/src/views/HomeView.vue:78): `MEDIA_FEATURE: 'ui-dna-section--accent'`
- [Line 83](/Users/liuchenghan/Developer/canonical-business-template-blackbox/frontend/src/views/HomeView.vue:83): `const featured = computed(() => resources.value.slice(0, dna.homepage.archetype === 'PREMIUM_VISUAL' ? 4 : 3))`
- [Line 122](/Users/liuchenghan/Developer/canonical-business-template-blackbox/frontend/src/views/HomeView.vue:122): `<template v-else-if="section === 'FEATURED_CATALOG' || section === 'POPULAR_ITEMS' || section === 'RECENT_ITEMS' || section === 'CATALOG_DISCOVERY'">`
- [Line 123](/Users/liuchenghan/Developer/canonical-business-template-blackbox/frontend/src/views/HomeView.vue:123): `<SectionHeader :title="section === 'POPULAR_ITEMS' ? t('uiDna.popularItems') : t('home.featuredCatalog')" :description="t('home.featuredCatalogDescription')" />`
- [Line 140](/Users/liuchenghan/Developer/canonical-business-template-blackbox/frontend/src/views/HomeView.vue:140): `<template v-else-if="section === 'CAPABILITY_GRID' || section === 'TRUST_SIGNALS' || section === 'HOW_IT_WORKS' || section === 'FEATURED_LOCATIONS'">`
- [Line 164](/Users/liuchenghan/Developer/canonical-business-template-blackbox/frontend/src/views/HomeView.vue:164): `<template v-else-if="section === 'MEDIA_FEATURE' || section === 'CTA_BAND' || section === 'STATS_BAND'">`

## frontend/src/views/user/ResourcesView.vue
- [Line 27](/Users/liuchenghan/Developer/canonical-business-template-blackbox/frontend/src/views/user/ResourcesView.vue:27): `const pageSize = computed(() => dna.catalog.archetype === 'DENSE_LIST' ? 12 : dna.catalog.archetype === 'SPLIT_LIST_DETAIL' ? 8 : 9)`
- [Line 34](/Users/liuchenghan/Developer/canonical-business-template-blackbox/frontend/src/views/user/ResourcesView.vue:34): `const res = await http.get<any, any>('/api/public/resources', { params: { ...query, page: page.value - 1, size: pageSize.value } })`
- [Line 61](/Users/liuchenghan/Developer/canonical-business-template-blackbox/frontend/src/views/user/ResourcesView.vue:61): `<div v-else-if="rows.length" class="listing-shell" :class="listing-shell--${dna.catalog.archetype}">`
- [Line 62](/Users/liuchenghan/Developer/canonical-business-template-blackbox/frontend/src/views/user/ResourcesView.vue:62): `<aside v-if="dna.catalog.archetype === 'CATEGORY_EXPLORER'" class="category-rail">`
- [Line 74](/Users/liuchenghan/Developer/canonical-business-template-blackbox/frontend/src/views/user/ResourcesView.vue:74): `<aside v-if="dna.catalog.archetype === 'SPLIT_LIST_DETAIL' && preview" class="split-preview">`
- [Line 82](/Users/liuchenghan/Developer/canonical-business-template-blackbox/frontend/src/views/user/ResourcesView.vue:82): `<PaginationBar v-if="total > pageSize" :page="page" :total="total" :size="pageSize" @change="page = $event; load()" />`

## frontend/src/views/user/ResourceDetailView.vue
- [Line 95](/Users/liuchenghan/Developer/canonical-business-template-blackbox/frontend/src/views/user/ResourceDetailView.vue:95): `<section class="detail-shell" :class="detail-shell--${dna.detail.archetype}">`
- [Line 100](/Users/liuchenghan/Developer/canonical-business-template-blackbox/frontend/src/views/user/ResourceDetailView.vue:100): `<div v-if="dna.detail.archetype === 'GALLERY_FIRST' && mediaEnabled(dna.media.detail)" class="thin-card">`
- [Line 105](/Users/liuchenghan/Developer/canonical-business-template-blackbox/frontend/src/views/user/ResourceDetailView.vue:105): `<div v-if="dna.detail.archetype !== 'SERVICE_DETAIL' && dna.detail.archetype !== 'GALLERY_FIRST' && mediaEnabled(dna.media.detail)" class="thin-card">`
- [Line 115](/Users/liuchenghan/Developer/canonical-business-template-blackbox/frontend/src/views/user/ResourceDetailView.vue:115): `<DetailSection v-if="dna.detail.archetype === 'SERVICE_DETAIL'" :title="t('uiDna.serviceProcess')">`

## frontend/src/views/admin/DashboardView.vue
- [Line 29](/Users/liuchenghan/Developer/canonical-business-template-blackbox/frontend/src/views/admin/DashboardView.vue:29): `const archetype = computed(() => dna.dashboard.admin)`
- [Line 30](/Users/liuchenghan/Developer/canonical-business-template-blackbox/frontend/src/views/admin/DashboardView.vue:30): `const sections = computed(() => dashboardSections[archetype.value])`
- [Line 31](/Users/liuchenghan/Developer/canonical-business-template-blackbox/frontend/src/views/admin/DashboardView.vue:31): `const executiveCharts = computed(() => analyticsCharts.value.filter(chart => sections.value.includes(chart.sectionType)))`
- [Line 53](/Users/liuchenghan/Developer/canonical-business-template-blackbox/frontend/src/views/admin/DashboardView.vue:53): `<section class="dashboard-shell" :class="dashboard-shell--${archetype}">`
- [Line 58](/Users/liuchenghan/Developer/canonical-business-template-blackbox/frontend/src/views/admin/DashboardView.vue:58): `<div v-if="archetype === 'EXECUTIVE' && executiveCharts.length" class="dashboard-chart-grid">`
- [Line 60](/Users/liuchenghan/Developer/canonical-business-template-blackbox/frontend/src/views/admin/DashboardView.vue:60): `v-for="chart in executiveCharts"`
- [Line 67](/Users/liuchenghan/Developer/canonical-business-template-blackbox/frontend/src/views/admin/DashboardView.vue:67): `v-else-if="archetype === 'EXECUTIVE'"`
- [Line 72](/Users/liuchenghan/Developer/canonical-business-template-blackbox/frontend/src/views/admin/DashboardView.vue:72): `<div v-if="archetype === 'OPERATIONAL' && showOperational" class="dashboard-board">`
- [Line 91](/Users/liuchenghan/Developer/canonical-business-template-blackbox/frontend/src/views/admin/DashboardView.vue:91): `<div v-else-if="archetype === 'PERSONAL_WORKSPACE' && showPersonal" class="dashboard-grid">`
- [Line 102](/Users/liuchenghan/Developer/canonical-business-template-blackbox/frontend/src/views/admin/DashboardView.vue:102): `<div v-else-if="archetype === 'ACCOUNT_CENTER' && showAccount" class="dashboard-grid">`

## frontend/src/views/dev/UIShowcaseView.vue
- [Line 19](/Users/liuchenghan/Developer/canonical-business-template-blackbox/frontend/src/views/dev/UIShowcaseView.vue:19): `import { applyUiDna, dashboardSections, palettes, uiDnaPresets, uiDnaReport, validHomepageSections, visualVariationRisk, type PresetName } from '../../config/uiDna'`
- [Line 28](/Users/liuchenghan/Developer/canonical-business-template-blackbox/frontend/src/views/dev/UIShowcaseView.vue:28): `const heroVariants = ['FULL_BLEED_MEDIA', 'SPLIT_MEDIA', 'SEARCH_HERO', 'SERVICE_HERO', 'EDITORIAL_HERO', 'MINIMAL_HERO']`
- [Line 29](/Users/liuchenghan/Developer/canonical-business-template-blackbox/frontend/src/views/dev/UIShowcaseView.vue:29): `const listingVariants = ['VISUAL_GRID', 'SEARCH_DIRECTORY', 'DENSE_LIST', 'CATEGORY_EXPLORER', 'SPLIT_LIST_DETAIL']`
- [Line 30](/Users/liuchenghan/Developer/canonical-business-template-blackbox/frontend/src/views/dev/UIShowcaseView.vue:30): `const detailVariants = ['TECHNICAL_DETAIL', 'PRODUCT_DETAIL', 'SERVICE_DETAIL', 'GALLERY_FIRST']`
- [Line 31](/Users/liuchenghan/Developer/canonical-business-template-blackbox/frontend/src/views/dev/UIShowcaseView.vue:31): `const dashboardVariants = ['EXECUTIVE', 'OPERATIONAL', 'PERSONAL_WORKSPACE', 'ACCOUNT_CENTER']`
- [Line 87](/Users/liuchenghan/Developer/canonical-business-template-blackbox/frontend/src/views/dev/UIShowcaseView.vue:87): `const authVariants = [`
- [Line 91](/Users/liuchenghan/Developer/canonical-business-template-blackbox/frontend/src/views/dev/UIShowcaseView.vue:91): `function switchPreset(key: PresetName) {`
- [Line 93](/Users/liuchenghan/Developer/canonical-business-template-blackbox/frontend/src/views/dev/UIShowcaseView.vue:93): `applyUiDna(uiDnaPresets[key])`
- [Line 119](/Users/liuchenghan/Developer/canonical-business-template-blackbox/frontend/src/views/dev/UIShowcaseView.vue:119): `<button v-for="(profile, key) in uiDnaPresets" :key="key" class="preset-chip" :class="{ active: key === selectedPreset }" @click="switchPreset(key as PresetName)">`
- [Line 197](/Users/liuchenghan/Developer/canonical-business-template-blackbox/frontend/src/views/dev/UIShowcaseView.vue:197): `<div class="chart-placeholder">{{ dashboardSections[variant as keyof typeof dashboardSections].join(' / ') }}</div>`

## requirement-workflow/planner/models.py
- [Line 55](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/planner/models.py:55): `class OpenAICompatiblePlanningModelClient(PlanningModelClient):`
- [Line 85](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/planner/models.py:85): `class HeuristicPlanningModelClient(PlanningModelClient):`
- [Line 287](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/planner/models.py:287): `def choose_profile(req, decisions):`
- [Line 309](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/planner/models.py:309): `def base_profile(kind):`

## requirement-workflow/planner/product_planner.py
- [Line 18](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/planner/product_planner.py:18): `MAX_REPAIR_ATTEMPTS = 2`
- [Line 42](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/planner/product_planner.py:42): `model_output = client.plan(request)`
- [Line 49](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/planner/product_planner.py:49): `if findings and repair_attempts < MAX_REPAIR_ATTEMPTS and repairable(findings) and not validate_only:`
- [Line 51](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/planner/product_planner.py:51): `model_output = client.repair(request, model_output, findings)`
- [Line 55](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/planner/product_planner.py:55): `write_artifacts(output_dir, artifacts, result, client, model, decisions)`
- [Line 79](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/planner/product_planner.py:79): `def write_artifacts(output_dir, artifacts, result, client, model, decisions):`

## requirement-workflow/planner/planning_validator.py
- [Line 53](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/planner/planning_validator.py:53): `enum_checks = [`
- [Line 54](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/planner/planning_validator.py:54): `("preset", "presets", "UI_DNA_INVALID"),`
- [Line 55](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/planner/planning_validator.py:55): `("palette", "palettes", "UI_DNA_INVALID"),`
- [Line 56](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/planner/planning_validator.py:56): `("homepageArchetype", "homepage", "UI_DNA_INVALID"),`
- [Line 57](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/planner/planning_validator.py:57): `("heroArchetype", "hero", "UI_DNA_INVALID"),`
- [Line 58](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/planner/planning_validator.py:58): `("listingArchetype", "listing", "UI_DNA_INVALID"),`
- [Line 59](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/planner/planning_validator.py:59): `("detailArchetype", "detail", "UI_DNA_INVALID"),`
- [Line 60](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/planner/planning_validator.py:60): `("authArchetype", "auth", "UI_DNA_INVALID"),`
- [Line 61](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/planner/planning_validator.py:61): `("mediaIntensity", "mediaIntensity", "UI_DNA_INVALID"),`
- [Line 63](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/planner/planning_validator.py:63): `for field, enum_name, code in enum_checks:`
- [Line 68](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/planner/planning_validator.py:68): `findings.append(finding("UI_DNA_INVALID", "BLOCKING", "Invalid dashboard archetype: %s" % item))`
- [Line 138](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/planner/planning_validator.py:138): `"uiDnaValid": not any(item["code"] == "UI_DNA_INVALID" for item in findings),`

## requirement-workflow/executor/conversion_executor.py
- [Line 60](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/executor/conversion_executor.py:60): `"APPLY_UI_DNA",`
- [Line 2277](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/executor/conversion_executor.py:2277): `op("APPLY_UI_DNA", "config/ui-dna.yaml", ["product-plan.yaml"])`
- [Line 3570](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/executor/conversion_executor.py:3570): `if operation["type"] == "APPLY_UI_DNA":`
- [Line 3572](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/executor/conversion_executor.py:3572): `write_config(output, "config/ui-dna.yaml", data)`
- [Line 3972](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/executor/conversion_executor.py:3972): `"APPLY_UI_DNA": "EXECUTION_UI_DNA_UNSUPPORTED",`

## requirement-workflow/semantic-blueprint/adapter.py
- [Line 19](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/semantic-blueprint/adapter.py:19): `P4_OPERATIONAL_UI_DNA = {`
- [Line 39](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/semantic-blueprint/adapter.py:39): `ui_dna = dict(P4_OPERATIONAL_UI_DNA)`
- [Line 56](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/semantic-blueprint/adapter.py:56): `"uiDna": ui_dna,`
- [Line 131](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/semantic-blueprint/adapter.py:131): `"uiDna": ui_dna,`
- [Line 397](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/semantic-blueprint/adapter.py:397): `ui = build_spec.get("uiDna", {}) or product_plan.get("uiDna", {})`
- [Line 398](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/semantic-blueprint/adapter.py:398): `if build_spec.get("uiDna") != product_plan.get("uiDna"):`
- [Line 399](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/semantic-blueprint/adapter.py:399): `findings.append({"code": "ADAPTER_P4_UI_DNA_CONFLICT", "severity": "BLOCKING", "message": "customer-build-spec uiDna must equal product-plan uiDna."})`
- [Line 406](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/semantic-blueprint/adapter.py:406): `findings.append({"code": "ADAPTER_P4_OPERATIONAL_UI_DNA_LITERAL", "severity": "BLOCKING", "message": "OPERATIONAL is a landing concept, not a supported P4 UI DNA enum value."})`

## requirement-workflow/tools/validate_conversion.py
- [Line 607](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/tools/validate_conversion.py:607): `def check_executive_chart_required(project):`
- [Line 616](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/tools/validate_conversion.py:616): `executive_has_chart = bool(re.search(r"EXECUTIVE\s*:\s*\[[^\]]*(TREND_CHART|COMPARISON_CHART|DISTRIBUTION_CHART)", ui_text, re.S))`
- [Line 618](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/tools/validate_conversion.py:618): `backend_has_grouping = "group by" in read_text(repositories).lower()`
- [Line 622](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/tools/validate_conversion.py:622): `if not executive_has_chart:`
- [Line 626](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/tools/validate_conversion.py:626): `if not backend_has_grouping:`
- [Line 635](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/tools/validate_conversion.py:635): `"executiveHasChartSection": executive_has_chart,`
- [Line 637](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/tools/validate_conversion.py:637): `"backendGroupingQueries": backend_has_grouping,`
- [Line 767](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/tools/validate_conversion.py:767): `checks["executiveChartRequired"] = check_executive_chart_required(project)`

## requirement-workflow/visual-validator/visual_qa_agent.py
- [Line 58](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/visual-validator/visual_qa_agent.py:58): `DETECTED_BY = {"DETERMINISTIC", "BOUNDED_AI_ASSISTED"}`
- [Line 1809](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/visual-validator/visual_qa_agent.py:1809): `def check_overflow(ctx, definition):`
- [Line 1822](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/visual-validator/visual_qa_agent.py:1822): `def check_gutters(ctx, definition):`
- [Line 1841](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/visual-validator/visual_qa_agent.py:1841): `def check_card_media(ctx, definition):`
- [Line 2006](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/visual-validator/visual_qa_agent.py:2006): `ctx.add_finding("MEDIA_SEMANTICS", "MEDIUM", "Media subject does not match intended domain", "A critical visible media slot appears unrelated to the planned customer subject.", expected=semantic.get("expectedSubject", "domain-relevant media"), actual=semantic, evidence=[evidence_item("SCREENSHOT", route=page.get("route"), role=page.get("role"), viewport=page.get("viewport"), actual=semantic)], affectedRoutes=[page.get("route")], affectedRoles=[page.get("role")], detectedBy="BOUNDED_AI_ASSISTED", confidence=semantic.get("confidence", "MEDIUM"))`

## requirement-workflow/blackbox/generation/ui_brief.py
- [Line 46](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/generation/ui_brief.py:46): `def generate_ui_design_brief(raw_requirements, acceptance_plan):`
- [Line 104](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/generation/ui_brief.py:104): `"compositionFingerprint": {`
- [Line 135](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/generation/ui_brief.py:135): `def write_ui_brief(output_dir, raw_requirements, acceptance_plan):`
- [Line 167](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/generation/ui_brief.py:167): `brief, machine, human = write_ui_brief(args.output, raw, plan)`

## requirement-workflow/blackbox/visual_qa/visual_qa.py
- [Line 128](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/visual_qa/visual_qa.py:128): `def evaluate_page(page, contract=None, unavailable_resources=None):`
- [Line 244](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/visual_qa/visual_qa.py:244): `def run_visual_qa(adapter_manifest_path, output_dir, contract_path=None, timeout_seconds=180, runtime_env=None, plan_path=None, runtime_context=None):`
- [Line 291](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/visual_qa/visual_qa.py:291): `result["obligationAccountingStage"] = "STAGE_4_BROWSER_E2E"`

## requirement-workflow/blackbox/ui_diversity/ui_diversity.py
- [Line 13](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/ui_diversity/ui_diversity.py:13): `DOMAIN_WORDS = {`
- [Line 46](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/ui_diversity/ui_diversity.py:46): `def normalize_token(value):`
- [Line 48](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/ui_diversity/ui_diversity.py:48): `normalized = ["domain" if piece in DOMAIN_WORDS else piece for piece in pieces]`
- [Line 97](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/ui_diversity/ui_diversity.py:97): `def compare_pair(left, right):`
- [Line 113](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/ui_diversity/ui_diversity.py:113): `collapse = requirements_differ and len(high) >= 6 and not workflow_difference`
- [Line 125](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/ui_diversity/ui_diversity.py:125): `def evaluate_diversity(systems):`

## requirement-workflow/blackbox/acceptance_revalidation.py
- [Line 52](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/acceptance_revalidation.py:52): `if self.config.get("diversityRequired"):`
- [Line 233](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/acceptance_revalidation.py:233): `def inspect_visual():`
- [Line 256](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/acceptance_revalidation.py:256): `if self.config.get("diversityRequired"):`
- [Line 267](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/acceptance_revalidation.py:267): `result["stage5"]["uiDiversity"] = diversity.evaluate_diversity(systems)`

## factory-v2/starter/frontend/src/config/uiDna.ts
- [Line 26](/Users/liuchenghan/Developer/canonical-business-template-blackbox/factory-v2/starter/frontend/src/config/uiDna.ts:26): `export function applyUiDna(palette = import.meta.env.VITE_UI_PALETTE || 'OUTDOOR_ICE') {`
- [Line 33](/Users/liuchenghan/Developer/canonical-business-template-blackbox/factory-v2/starter/frontend/src/config/uiDna.ts:33): `root.dataset.navTone = 'dark'`
- [Line 34](/Users/liuchenghan/Developer/canonical-business-template-blackbox/factory-v2/starter/frontend/src/config/uiDna.ts:34): `root.dataset.density = 'medium'`
- [Line 35](/Users/liuchenghan/Developer/canonical-business-template-blackbox/factory-v2/starter/frontend/src/config/uiDna.ts:35): `root.dataset.radius = 'small'`
- [Line 36](/Users/liuchenghan/Developer/canonical-business-template-blackbox/factory-v2/starter/frontend/src/config/uiDna.ts:36): `root.dataset.elevation = 'subtle'`

## factory-v2/factory/ui_floor.py
- [Line 23](/Users/liuchenghan/Developer/canonical-business-template-blackbox/factory-v2/factory/ui_floor.py:23): `def check_ui_floor(source):`

## factory-v2/factory/finishing.py
- [Line 12](/Users/liuchenghan/Developer/canonical-business-template-blackbox/factory-v2/factory/finishing.py:12): `from .ui_floor import check_ui_floor`
- [Line 44](/Users/liuchenghan/Developer/canonical-business-template-blackbox/factory-v2/factory/finishing.py:44): `def presentation_path(name):`
- [Line 79](/Users/liuchenghan/Developer/canonical-business-template-blackbox/factory-v2/factory/finishing.py:79): `result = {'status': 'FAIL', 'providerInvocations': 0, 'repairRounds': 0,`
- [Line 119](/Users/liuchenghan/Developer/canonical-business-template-blackbox/factory-v2/factory/finishing.py:119): `result['providerInvocations'] = 1`
- [Line 120](/Users/liuchenghan/Developer/canonical-business-template-blackbox/factory-v2/factory/finishing.py:120): `finisher.finish(frontend, deepcopy(accepted), requirements, inputs, result['screenshots'], evidence / 'provider')`
- [Line 128](/Users/liuchenghan/Developer/canonical-business-template-blackbox/factory-v2/factory/finishing.py:128): `check_ui_floor(workspace)`

## factory-v2/prompts/product-finisher.md
- [Line 5](/Users/liuchenghan/Developer/canonical-business-template-blackbox/factory-v2/prompts/product-finisher.md:5): `missing business functionality. One invocation only: no planner, critic, media agent,`
- [Line 24](/Users/liuchenghan/Developer/canonical-business-template-blackbox/factory-v2/prompts/product-finisher.md:24): `You may substantially restructure frontend presentation. Functional preservation does`
- [Line 35](/Users/liuchenghan/Developer/canonical-business-template-blackbox/factory-v2/prompts/product-finisher.md:35): `files may change. src/api/, src/stores/, src/router/, src/config/, packages, smoke tests,`

## factory-v2/starter/frontend/src/compositions/HeroSection.vue
- [Line 6](/Users/liuchenghan/Developer/canonical-business-template-blackbox/factory-v2/starter/frontend/src/compositions/HeroSection.vue:6): `<section class="hero-section hero-section--SPLIT_MEDIA">`

## factory-v2/starter/frontend/src/compositions/MediaBrowse.vue
- [Line 33](/Users/liuchenghan/Developer/canonical-business-template-blackbox/factory-v2/starter/frontend/src/compositions/MediaBrowse.vue:33): `<div v-else-if="visible.length" class="listing-shell listing-shell--SEARCH_DIRECTORY">`

## factory-v2/starter/frontend/src/compositions/ProductLanding.vue
- [Line 2](/Users/liuchenghan/Developer/canonical-business-template-blackbox/factory-v2/starter/frontend/src/compositions/ProductLanding.vue:2): `import HeroSection from './HeroSection.vue'`
- [Line 20](/Users/liuchenghan/Developer/canonical-business-template-blackbox/factory-v2/starter/frontend/src/compositions/ProductLanding.vue:20): `sections: () => ['quick', 'featured', 'capabilities', 'announcements']`
- [Line 26](/Users/liuchenghan/Developer/canonical-business-template-blackbox/factory-v2/starter/frontend/src/compositions/ProductLanding.vue:26): `<HeroSection :title="title" :description="description" :eyebrow="eyebrow" :cta="cta" @cta="$emit('cta')">`
- [Line 28](/Users/liuchenghan/Developer/canonical-business-template-blackbox/factory-v2/starter/frontend/src/compositions/ProductLanding.vue:28): `</HeroSection>`
- [Line 32](/Users/liuchenghan/Developer/canonical-business-template-blackbox/factory-v2/starter/frontend/src/compositions/ProductLanding.vue:32): `<section v-for="section in sections" :key="section" class="ui-dna-section" :class="{ 'ui-dna-section--band': section === 'announcements' }" :data-section="section">`
- [Line 34](/Users/liuchenghan/Developer/canonical-business-template-blackbox/factory-v2/starter/frontend/src/compositions/ProductLanding.vue:34): `<QuickActionCard v-for="action in quickActions" :key="action.id" :title="action.title" :description="action.description" :action="action.action" @click="$emit('action', action.id)" />`
- [Line 38](/Users/liuchenghan/Developer/canonical-business-template-blackbox/factory-v2/starter/frontend/src/compositions/ProductLanding.vue:38): `<div v-if="featured.length" class="entity-grid"><EntityCard v-for="r in featured" :key="r.id" :entity="r" @action="$emit('inspect', $event)" /></div>`
- [Line 43](/Users/liuchenghan/Developer/canonical-business-template-blackbox/factory-v2/starter/frontend/src/compositions/ProductLanding.vue:43): `<div class="capability-grid"><article v-for="item in capabilities" :key="item.title" class="capability-tile"><strong>{{ item.title }}</strong><span class="card-meta">{{ item.description }}</span></article></div>`
- [Line 47](/Users/liuchenghan/Developer/canonical-business-template-blackbox/factory-v2/starter/frontend/src/compositions/ProductLanding.vue:47): `<div class="content-grid"><article v-for="item in announcements" :key="item.id" class="thin-card"><strong>{{ item.title }}</strong><p>{{ item.content }}</p></article></div>`

## factory-v2/starter/frontend/src/compositions/OperationalDashboard.vue
- [Line 28](/Users/liuchenghan/Developer/canonical-business-template-blackbox/factory-v2/starter/frontend/src/compositions/OperationalDashboard.vue:28): `<section class="dashboard-shell dashboard-shell--OPERATIONAL">`

