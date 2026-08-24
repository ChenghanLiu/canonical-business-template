export type PaletteName = 'SCIENTIFIC_BLUE' | 'INDUSTRIAL_DARK' | 'OUTDOOR_ICE' | 'WARM_LIFESTYLE' | 'PREMIUM_NEUTRAL' | 'HEALTHCARE_CLEAN'
export type Personality = 'scientific' | 'institutional' | 'technical' | 'industrial' | 'outdoor' | 'premium' | 'warm' | 'editorial' | 'minimal' | 'professional' | 'service-oriented'
export type Density = 'compact' | 'medium' | 'relaxed'
export type Whitespace = 'compact' | 'medium' | 'generous'
export type Radius = 'small' | 'medium' | 'large'
export type Elevation = 'flat' | 'subtle' | 'elevated'
export type HomepageArchetype = 'INSTITUTIONAL' | 'MARKETPLACE' | 'PREMIUM_VISUAL' | 'SERVICE_FIRST' | 'EDITORIAL'
export type HeroVariant = 'FULL_BLEED_MEDIA' | 'SPLIT_MEDIA' | 'SEARCH_HERO' | 'SERVICE_HERO' | 'EDITORIAL_HERO' | 'MINIMAL_HERO'
export type HomepageSectionId = 'FEATURED_CATALOG' | 'CATEGORY_EXPLORER' | 'ANNOUNCEMENT_STRIP' | 'EDITORIAL_FEATURE' | 'MEDIA_FEATURE' | 'QUICK_ACTIONS' | 'TRUST_SIGNALS' | 'HOW_IT_WORKS' | 'POPULAR_ITEMS' | 'RECENT_ITEMS' | 'FEATURED_LOCATIONS' | 'CAPABILITY_GRID' | 'STATS_BAND' | 'CTA_BAND' | 'SEARCH_DISCOVERY' | 'CATALOG_DISCOVERY' | 'ANNOUNCEMENTS'
export type ListingArchetype = 'VISUAL_GRID' | 'SEARCH_DIRECTORY' | 'DENSE_LIST' | 'CATEGORY_EXPLORER' | 'SPLIT_LIST_DETAIL' | 'EDITORIAL_CARDS'
export type DetailArchetype = 'TECHNICAL_DETAIL' | 'PRODUCT_DETAIL' | 'SERVICE_DETAIL' | 'GALLERY_FIRST'
export type DashboardArchetype = 'EXECUTIVE' | 'OPERATIONAL' | 'PERSONAL_WORKSPACE' | 'ACCOUNT_CENTER'
export type DashboardSectionId = 'KPI_STRIP' | 'TREND_CHART' | 'COMPARISON_CHART' | 'DISTRIBUTION_CHART' | 'ACTION_QUEUE' | 'ATTENTION_REQUIRED' | 'ACTIVITY_TIMELINE' | 'QUICK_ACTIONS' | 'STATUS_DISTRIBUTION' | 'WORKLOAD_PANEL' | 'SCHEDULE_PANEL' | 'RECENT_ITEMS' | 'NOTIFICATION_FEED' | 'PROGRESS_OVERVIEW'
export type NavigationStyle = 'STANDARD_HEADER' | 'DARK_HEADER' | 'TRANSPARENT_HERO_HEADER' | 'COMPACT_APP_HEADER'
export type NavigationTone = 'light' | 'dark' | 'transparent'
export type MediaIntensity = 'none' | 'low' | 'medium' | 'high' | 'very-high'
export type AuthArchetype = 'MINIMAL' | 'SPLIT_MEDIA'
export type ListingMediaRatio = '1 / 1' | '4 / 3' | '3 / 2' | '16 / 10'
export type PresetName = 'SCIENTIFIC_INSTITUTIONAL' | 'INDUSTRIAL_SERVICE' | 'OUTDOOR_PREMIUM' | 'WARM_MARKETPLACE'

export type Palette = {
  canvas: string
  surface: string
  surfaceMuted: string
  header: string
  headerText: string
  primary: string
  primaryHover: string
  accent: string
  accentMuted: string
  text: string
  textMuted: string
  border: string
  borderStrong: string
  heroBackground: string
  heroText: string
  selectedState: string
  success: string
  warning: string
  danger: string
  info: string
}

export type UiDna = {
  preset: PresetName
  product: { personality: Personality[] }
  color: { palette: PaletteName; mode: 'light'; contrast: 'medium' | 'high'; saturation: 'restrained' | 'balanced' | 'vivid' }
  layout: { density: Density; whitespace: Whitespace; radius: Radius; elevation: Elevation }
  homepage: { archetype: HomepageArchetype; hero: HeroVariant; sections: HomepageSectionId[] }
  catalog: { archetype: ListingArchetype; cardStyle: 'TECHNICAL' | 'VISUAL' | 'COMPACT' | 'EDITORIAL'; mediaIntensity: MediaIntensity; mediaRatio: ListingMediaRatio }
  detail: { archetype: DetailArchetype; mediaLayout: 'SIDE_GALLERY' | 'TOP_GALLERY' | 'INLINE_GALLERY' | 'LOW_MEDIA' }
  dashboard: { admin: DashboardArchetype; operator: DashboardArchetype; worker: DashboardArchetype; user: DashboardArchetype }
  auth: { archetype: AuthArchetype; mediaIntensity: MediaIntensity; mediaUrl?: string }
  navigation: { style: NavigationStyle; tone: NavigationTone }
  media: { homepage: MediaIntensity; catalog: MediaIntensity; detail: MediaIntensity; dashboard: MediaIntensity }
  variation: { foundationFreedom: 'low'; archetypeFreedom: 'medium'; compositionFreedom: 'high'; brandFreedom: 'high' }
}

export const palettes: Record<PaletteName, Palette> = {
  SCIENTIFIC_BLUE: {
    canvas: '#f5f8fc', surface: '#ffffff', surfaceMuted: '#e9f0f8', header: '#10243f', headerText: '#f8fbff',
    primary: '#2454a6', primaryHover: '#1d4385', accent: '#2b8fb8', accentMuted: '#d7edf6',
    text: '#172033', textMuted: '#526071', border: '#d6e0ec', borderStrong: '#8fa3bc',
    heroBackground: '#dfeaf6', heroText: '#10243f', selectedState: '#cfe1f6',
    success: '#16805c', warning: '#a76416', danger: '#b63c3c', info: '#2454a6'
  },
  INDUSTRIAL_DARK: {
    canvas: '#111416', surface: '#1b2024', surfaceMuted: '#252b30', header: '#080a0c', headerText: '#f4f6f7',
    primary: '#d56b2c', primaryHover: '#b95724', accent: '#c6a15b', accentMuted: '#3c3325',
    text: '#f2f4f5', textMuted: '#aeb7bd', border: '#343c43', borderStrong: '#65717a',
    heroBackground: '#1f252a', heroText: '#ffffff', selectedState: '#3b2b20',
    success: '#39a875', warning: '#d4a245', danger: '#e0574f', info: '#5fa8d3'
  },
  OUTDOOR_ICE: {
    canvas: '#eef7f8', surface: '#ffffff', surfaceMuted: '#dcecee', header: '#12353d', headerText: '#f4fdff',
    primary: '#0e6f7f', primaryHover: '#0b5966', accent: '#e4a629', accentMuted: '#f6e8bf',
    text: '#143038', textMuted: '#557079', border: '#c8dcdf', borderStrong: '#7ba3aa',
    heroBackground: '#cfe7ec', heroText: '#0e2d34', selectedState: '#b9dce3',
    success: '#218865', warning: '#b88213', danger: '#c84b4b', info: '#0e6f7f'
  },
  WARM_LIFESTYLE: {
    canvas: '#fff7f1', surface: '#ffffff', surfaceMuted: '#fee9dc', header: '#543528', headerText: '#fff9f4',
    primary: '#cf6b3d', primaryHover: '#a95631', accent: '#bf4f75', accentMuted: '#f9d9e4',
    text: '#39251d', textMuted: '#72584c', border: '#efd5c5', borderStrong: '#c99d83',
    heroBackground: '#f9dfcd', heroText: '#3d271e', selectedState: '#f6d7c3',
    success: '#337d5b', warning: '#b97c25', danger: '#ba4b45', info: '#9a5cc0'
  },
  PREMIUM_NEUTRAL: {
    canvas: '#f5f2ee', surface: '#fffdf9', surfaceMuted: '#e9e2d9', header: '#171514', headerText: '#faf7f1',
    primary: '#7a243f', primaryHover: '#621d33', accent: '#a9854f', accentMuted: '#eadfc9',
    text: '#26211d', textMuted: '#645c53', border: '#ddd2c4', borderStrong: '#a8957f',
    heroBackground: '#e7ded1', heroText: '#201b18', selectedState: '#ead8bd',
    success: '#3d7c58', warning: '#a06f22', danger: '#a94442', info: '#556b8e'
  },
  HEALTHCARE_CLEAN: {
    canvas: '#f7fbfb', surface: '#ffffff', surfaceMuted: '#e8f5f3', header: '#0f3d46', headerText: '#f6ffff',
    primary: '#167c80', primaryHover: '#116568', accent: '#6bbf9d', accentMuted: '#d8f2e8',
    text: '#183134', textMuted: '#597175', border: '#d3e6e4', borderStrong: '#86aaa7',
    heroBackground: '#dff3f0', heroText: '#14363c', selectedState: '#c8ebe5',
    success: '#20835f', warning: '#b88720', danger: '#bd4b4f', info: '#167c80'
  }
}

export const validHomepageSections: HomepageSectionId[] = ['FEATURED_CATALOG', 'CATEGORY_EXPLORER', 'ANNOUNCEMENT_STRIP', 'EDITORIAL_FEATURE', 'MEDIA_FEATURE', 'QUICK_ACTIONS', 'TRUST_SIGNALS', 'HOW_IT_WORKS', 'POPULAR_ITEMS', 'RECENT_ITEMS', 'FEATURED_LOCATIONS', 'CAPABILITY_GRID', 'STATS_BAND', 'CTA_BAND', 'SEARCH_DISCOVERY', 'CATALOG_DISCOVERY', 'ANNOUNCEMENTS']

export const dashboardSections: Record<DashboardArchetype, DashboardSectionId[]> = {
  EXECUTIVE: ['KPI_STRIP', 'TREND_CHART', 'DISTRIBUTION_CHART', 'COMPARISON_CHART', 'ATTENTION_REQUIRED', 'RECENT_ITEMS', 'QUICK_ACTIONS'],
  OPERATIONAL: ['ACTION_QUEUE', 'WORKLOAD_PANEL', 'SCHEDULE_PANEL', 'ATTENTION_REQUIRED', 'STATUS_DISTRIBUTION'],
  PERSONAL_WORKSPACE: ['PROGRESS_OVERVIEW', 'ACTION_QUEUE', 'SCHEDULE_PANEL', 'NOTIFICATION_FEED', 'RECENT_ITEMS'],
  ACCOUNT_CENTER: ['PROGRESS_OVERVIEW', 'RECENT_ITEMS', 'NOTIFICATION_FEED', 'QUICK_ACTIONS']
}

const baseVariation = { foundationFreedom: 'low', archetypeFreedom: 'medium', compositionFreedom: 'high', brandFreedom: 'high' } as const

export const uiDnaPresets: Record<PresetName, UiDna> = {
  SCIENTIFIC_INSTITUTIONAL: {
    preset: 'SCIENTIFIC_INSTITUTIONAL',
    product: { personality: ['scientific', 'institutional', 'technical'] },
    color: { palette: 'SCIENTIFIC_BLUE', mode: 'light', contrast: 'medium', saturation: 'restrained' },
    layout: { density: 'medium', whitespace: 'medium', radius: 'medium', elevation: 'subtle' },
    homepage: { archetype: 'INSTITUTIONAL', hero: 'SPLIT_MEDIA', sections: ['QUICK_ACTIONS', 'FEATURED_CATALOG', 'CAPABILITY_GRID', 'ANNOUNCEMENT_STRIP', 'TRUST_SIGNALS'] },
    catalog: { archetype: 'SEARCH_DIRECTORY', cardStyle: 'TECHNICAL', mediaIntensity: 'medium', mediaRatio: '3 / 2' },
    detail: { archetype: 'TECHNICAL_DETAIL', mediaLayout: 'SIDE_GALLERY' },
    dashboard: { admin: 'EXECUTIVE', operator: 'OPERATIONAL', worker: 'PERSONAL_WORKSPACE', user: 'ACCOUNT_CENTER' },
    auth: { archetype: 'MINIMAL', mediaIntensity: 'none' },
    navigation: { style: 'STANDARD_HEADER', tone: 'dark' },
    media: { homepage: 'medium', catalog: 'medium', detail: 'high', dashboard: 'low' },
    variation: baseVariation
  },
  INDUSTRIAL_SERVICE: {
    preset: 'INDUSTRIAL_SERVICE',
    product: { personality: ['industrial', 'service-oriented', 'professional'] },
    color: { palette: 'INDUSTRIAL_DARK', mode: 'light', contrast: 'high', saturation: 'balanced' },
    layout: { density: 'medium', whitespace: 'compact', radius: 'small', elevation: 'flat' },
    homepage: { archetype: 'SERVICE_FIRST', hero: 'SERVICE_HERO', sections: ['SEARCH_DISCOVERY', 'HOW_IT_WORKS', 'CATEGORY_EXPLORER', 'TRUST_SIGNALS', 'FEATURED_CATALOG', 'CTA_BAND'] },
    catalog: { archetype: 'CATEGORY_EXPLORER', cardStyle: 'TECHNICAL', mediaIntensity: 'medium', mediaRatio: '4 / 3' },
    detail: { archetype: 'SERVICE_DETAIL', mediaLayout: 'INLINE_GALLERY' },
    dashboard: { admin: 'OPERATIONAL', operator: 'OPERATIONAL', worker: 'PERSONAL_WORKSPACE', user: 'ACCOUNT_CENTER' },
    auth: { archetype: 'MINIMAL', mediaIntensity: 'none' },
    navigation: { style: 'DARK_HEADER', tone: 'dark' },
    media: { homepage: 'high', catalog: 'medium', detail: 'medium', dashboard: 'low' },
    variation: baseVariation
  },
  OUTDOOR_PREMIUM: {
    preset: 'OUTDOOR_PREMIUM',
    product: { personality: ['outdoor', 'premium', 'editorial'] },
    color: { palette: 'OUTDOOR_ICE', mode: 'light', contrast: 'medium', saturation: 'balanced' },
    layout: { density: 'relaxed', whitespace: 'generous', radius: 'large', elevation: 'elevated' },
    homepage: { archetype: 'PREMIUM_VISUAL', hero: 'FULL_BLEED_MEDIA', sections: ['MEDIA_FEATURE', 'FEATURED_CATALOG', 'EDITORIAL_FEATURE', 'POPULAR_ITEMS', 'CTA_BAND'] },
    catalog: { archetype: 'VISUAL_GRID', cardStyle: 'VISUAL', mediaIntensity: 'very-high', mediaRatio: '16 / 10' },
    detail: { archetype: 'GALLERY_FIRST', mediaLayout: 'TOP_GALLERY' },
    dashboard: { admin: 'EXECUTIVE', operator: 'OPERATIONAL', worker: 'PERSONAL_WORKSPACE', user: 'ACCOUNT_CENTER' },
    auth: { archetype: 'SPLIT_MEDIA', mediaIntensity: 'high', mediaUrl: '/auth/login-hero.jpg' },
    navigation: { style: 'TRANSPARENT_HERO_HEADER', tone: 'transparent' },
    media: { homepage: 'very-high', catalog: 'very-high', detail: 'very-high', dashboard: 'medium' },
    variation: baseVariation
  },
  WARM_MARKETPLACE: {
    preset: 'WARM_MARKETPLACE',
    product: { personality: ['warm', 'professional', 'editorial'] },
    color: { palette: 'WARM_LIFESTYLE', mode: 'light', contrast: 'medium', saturation: 'balanced' },
    layout: { density: 'relaxed', whitespace: 'medium', radius: 'large', elevation: 'subtle' },
    homepage: { archetype: 'MARKETPLACE', hero: 'SEARCH_HERO', sections: ['SEARCH_DISCOVERY', 'CATEGORY_EXPLORER', 'FEATURED_CATALOG', 'POPULAR_ITEMS', 'ANNOUNCEMENT_STRIP', 'CTA_BAND'] },
    catalog: { archetype: 'VISUAL_GRID', cardStyle: 'VISUAL', mediaIntensity: 'high', mediaRatio: '4 / 3' },
    detail: { archetype: 'PRODUCT_DETAIL', mediaLayout: 'SIDE_GALLERY' },
    dashboard: { admin: 'EXECUTIVE', operator: 'OPERATIONAL', worker: 'PERSONAL_WORKSPACE', user: 'ACCOUNT_CENTER' },
    auth: { archetype: 'SPLIT_MEDIA', mediaIntensity: 'medium', mediaUrl: '/auth/login-hero.jpg' },
    navigation: { style: 'STANDARD_HEADER', tone: 'light' },
    media: { homepage: 'high', catalog: 'high', detail: 'high', dashboard: 'low' },
    variation: baseVariation
  }
}

export const fallbackPreset: PresetName = 'SCIENTIFIC_INSTITUTIONAL'

function normalizePreset(value: unknown): PresetName {
  const key = String(value || fallbackPreset).toUpperCase()
  return key in uiDnaPresets ? key as PresetName : fallbackPreset
}

function sanitizeSections(sections: HomepageSectionId[]) {
  const filtered = sections.filter((section) => validHomepageSections.includes(section))
  return filtered.length ? filtered : uiDnaPresets[fallbackPreset].homepage.sections
}

export const activeUiDna: UiDna = (() => {
  const preset = normalizePreset(import.meta.env.VITE_UI_DNA_PRESET)
  const dna = uiDnaPresets[preset]
  return { ...dna, homepage: { ...dna.homepage, sections: sanitizeSections(dna.homepage.sections) } }
})()

export function applyUiDna(dna: UiDna) {
  const root = document.documentElement
  root.dataset.uiDnaPreset = dna.preset
  root.dataset.palette = dna.color.palette
  root.dataset.density = dna.layout.density
  root.dataset.whitespace = dna.layout.whitespace
  root.dataset.radius = dna.layout.radius
  root.dataset.elevation = dna.layout.elevation
  root.dataset.nav = dna.navigation.style
  root.dataset.navTone = dna.navigation.tone
  root.dataset.home = dna.homepage.archetype
  root.dataset.hero = dna.homepage.hero
  root.dataset.catalog = dna.catalog.archetype
  root.dataset.detail = dna.detail.archetype
  root.dataset.dashboard = dna.dashboard.admin
  root.dataset.auth = dna.auth.archetype
  root.style.setProperty('--listing-media-ratio', dna.catalog.mediaRatio)
}

export function mediaEnabled(value: MediaIntensity) {
  return value !== 'none'
}

export function visualVariationRisk(dna: UiDna) {
  const base = uiDnaPresets[fallbackPreset]
  const matches = [
    dna.color.palette === base.color.palette,
    dna.homepage.archetype === base.homepage.archetype,
    dna.catalog.archetype === base.catalog.archetype,
    dna.detail.archetype === base.detail.archetype,
    dna.dashboard.admin === base.dashboard.admin,
    dna.homepage.sections.join('|') === base.homepage.sections.join('|'),
    JSON.stringify(dna.media) === JSON.stringify(base.media)
  ].filter(Boolean).length
  return matches >= 5 ? 'LOW_VISUAL_VARIATION' : 'DIFFERENTIATED'
}

export const uiDnaReport = {
  preset: activeUiDna.preset,
  palette: activeUiDna.color.palette,
  personality: activeUiDna.product.personality,
  homepageArchetype: activeUiDna.homepage.archetype,
  hero: activeUiDna.homepage.hero,
  homepageSections: activeUiDna.homepage.sections,
  listingArchetype: activeUiDna.catalog.archetype,
  listingMediaRatio: activeUiDna.catalog.mediaRatio,
  detailArchetype: activeUiDna.detail.archetype,
  dashboardArchetypes: activeUiDna.dashboard,
  authArchetype: activeUiDna.auth.archetype,
  mediaIntensity: activeUiDna.media,
  density: activeUiDna.layout.density,
  radius: activeUiDna.layout.radius,
  elevation: activeUiDna.layout.elevation,
  navigationStyle: activeUiDna.navigation.style,
  visualVariation: visualVariationRisk(activeUiDna)
}

export type BrandPreset = PaletteName
export type HomeVariant = HomepageArchetype
export type ListingVariant = ListingArchetype
export type DetailVariant = DetailArchetype
export type DashboardVariant = DashboardArchetype
export type UserCenterVariant = 'ACCOUNT_CENTER'
export type UiProfile = UiDna
export const uiProfiles = uiDnaPresets
export const activeUiProfile = activeUiDna
export const applyUiProfile = applyUiDna
