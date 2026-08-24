<script setup lang="ts">
import { computed, ref } from 'vue'
import AppHeader from '../../components/ui/AppHeader.vue'
import HeroSection from '../../components/ui/HeroSection.vue'
import SectionHeader from '../../components/ui/SectionHeader.vue'
import PageHeader from '../../components/ui/PageHeader.vue'
import QuickActionCard from '../../components/ui/QuickActionCard.vue'
import EntityCard from '../../components/ui/EntityCard.vue'
import MetricCard from '../../components/ui/MetricCard.vue'
import StatusBadge from '../../components/ui/StatusBadge.vue'
import FilterBar from '../../components/ui/FilterBar.vue'
import PaginationBar from '../../components/ui/PaginationBar.vue'
import DetailSection from '../../components/ui/DetailSection.vue'
import EmptyState from '../../components/ui/EmptyState.vue'
import LoadingState from '../../components/ui/LoadingState.vue'
import ErrorState from '../../components/ui/ErrorState.vue'
import MediaPlaceholder from '../../components/ui/MediaPlaceholder.vue'
import DashboardChart, { type DashboardChartView } from '../../components/dashboard/DashboardChart.vue'
import { applyUiDna, dashboardSections, palettes, uiDnaPresets, uiDnaReport, validHomepageSections, visualVariationRisk, type PresetName } from '../../config/uiDna'
import { demoEntities } from '../../config/demoContent'
import { t } from '../../locales'
import { term } from '../../config/terminology'

const selectedPreset = ref<PresetName>(uiDnaReport.preset)
const search = ref('')
const category = ref('')
const current = computed(() => uiDnaPresets[selectedPreset.value])
const heroVariants = ['FULL_BLEED_MEDIA', 'SPLIT_MEDIA', 'SEARCH_HERO', 'SERVICE_HERO', 'EDITORIAL_HERO', 'MINIMAL_HERO']
const listingVariants = ['VISUAL_GRID', 'SEARCH_DIRECTORY', 'DENSE_LIST', 'CATEGORY_EXPLORER', 'SPLIT_LIST_DETAIL']
const detailVariants = ['TECHNICAL_DETAIL', 'PRODUCT_DETAIL', 'SERVICE_DETAIL', 'GALLERY_FIRST']
const dashboardVariants = ['EXECUTIVE', 'OPERATIONAL', 'PERSONAL_WORKSPACE', 'ACCOUNT_CENTER']
const showcaseCharts: DashboardChartView[] = [
  {
    key: 'showcaseTrend',
    sectionType: 'TREND_CHART',
    visualType: 'LINE',
    metric: 'COUNT_OVER_TIME',
    source: 'TASK',
    titleKey: 'dashboard.analytics.tasksTrend',
    descriptionKey: 'dashboard.analytics.tasksTrendDescription',
    xLabelKey: 'dashboard.analytics.dateAxis',
    yLabelKey: 'dashboard.analytics.countAxis',
    labels: ['2026-08-18', '2026-08-19', '2026-08-20', '2026-08-21'],
    series: [{ key: 'tasks', nameKey: 'dashboard.analytics.seriesTasks', values: [4, 7, 2, 8] }],
    data: [],
    empty: false
  },
  {
    key: 'showcaseComparison',
    sectionType: 'COMPARISON_CHART',
    visualType: 'BAR',
    metric: 'CATEGORY_COMPARISON',
    source: 'CATALOG',
    titleKey: 'dashboard.analytics.catalogCategoryComparison',
    descriptionKey: 'dashboard.analytics.catalogCategoryComparisonDescription',
    xLabelKey: 'dashboard.analytics.categoryAxis',
    yLabelKey: 'dashboard.analytics.countAxis',
    labels: ['Room', 'Equipment', 'Service'],
    series: [{ key: 'catalog', nameKey: 'dashboard.analytics.seriesCatalogItems', values: [12, 8, 5] }],
    data: [
      { key: 'Room', label: 'Room', value: 12 },
      { key: 'Equipment', label: 'Equipment', value: 8 },
      { key: 'Service', label: 'Service', value: 5 }
    ],
    empty: false
  },
  {
    key: 'showcaseDistribution',
    sectionType: 'DISTRIBUTION_CHART',
    visualType: 'DOUGHNUT',
    metric: 'STATUS_DISTRIBUTION',
    source: 'CATALOG',
    titleKey: 'dashboard.analytics.catalogStatusDistribution',
    descriptionKey: 'dashboard.analytics.catalogStatusDistributionDescription',
    xLabelKey: 'dashboard.analytics.statusAxis',
    yLabelKey: 'dashboard.analytics.countAxis',
    labels: ['ACTIVE', 'MAINTENANCE', 'INACTIVE'],
    series: [{ key: 'status', nameKey: 'dashboard.analytics.seriesCount', values: [18, 3, 1] }],
    data: [
      { key: 'ACTIVE', labelKey: 'status.ACTIVE', label: 'ACTIVE', value: 18 },
      { key: 'MAINTENANCE', labelKey: 'status.MAINTENANCE', label: 'MAINTENANCE', value: 3 },
      { key: 'INACTIVE', labelKey: 'status.INACTIVE', label: 'INACTIVE', value: 1 }
    ],
    empty: false
  }
]
const authVariants = [
  { key: 'MINIMAL', description: t('uiDna.authMinimal') },
  { key: 'SPLIT_MEDIA', description: t('uiDna.authSplitMedia') }
]
function switchPreset(key: PresetName) {
  selectedPreset.value = key
  applyUiDna(uiDnaPresets[key])
}
</script>

<template>
  <div class="showcase-shell">
    <AppHeader mode="public" />
    <main class="showcase">
      <PageHeader :eyebrow="t('uiDna.developmentRoute')" :title="t('uiDna.showcaseTitle')" :description="t('uiDna.showcaseDescription')" />

      <section class="showcase-panel">
        <SectionHeader :title="t('uiDna.currentDna')" :description="t('uiDna.currentDnaDescription')" />
        <div class="dna-report-grid">
          <code>{{ uiDnaReport.preset }}</code>
          <code>{{ uiDnaReport.palette }}</code>
          <code>{{ uiDnaReport.homepageArchetype }} / {{ uiDnaReport.hero }}</code>
          <code>{{ uiDnaReport.listingArchetype }} / {{ uiDnaReport.listingMediaRatio }} / {{ uiDnaReport.detailArchetype }}</code>
          <code>{{ uiDnaReport.authArchetype }}</code>
          <code>{{ uiDnaReport.navigationStyle }}</code>
          <code>{{ uiDnaReport.visualVariation }}</code>
        </div>
      </section>

      <section class="showcase-panel">
        <SectionHeader :title="t('uiDna.presets')" :description="t('uiDna.presetsDescription')" />
        <div class="preset-grid">
          <button v-for="(profile, key) in uiDnaPresets" :key="key" class="preset-chip" :class="{ active: key === selectedPreset }" @click="switchPreset(key as PresetName)">
            <strong>{{ key }}</strong>
            <span>{{ profile.color.palette }} / {{ profile.homepage.archetype }} / {{ profile.catalog.archetype }} / {{ visualVariationRisk(profile) }}</span>
          </button>
        </div>
      </section>

      <section class="showcase-panel">
        <SectionHeader :title="t('uiDna.palettes')" :description="t('uiDna.paletteDescription')" />
        <div class="token-grid">
          <article v-for="(palette, name) in palettes" :key="name" class="thin-card">
            <strong>{{ name }}</strong>
            <div class="token-grid">
              <div class="token-swatch" :style="{ background: palette.canvas, color: palette.text }">{{ t('uiDna.canvas') }}</div>
              <div class="token-swatch" :style="{ background: palette.header, color: palette.headerText }">{{ t('uiDna.header') }}</div>
              <div class="token-swatch" :style="{ background: palette.primary }">{{ t('uiDna.primary') }}</div>
              <div class="token-swatch" :style="{ background: palette.accent }">{{ t('uiDna.accent') }}</div>
            </div>
          </article>
        </div>
      </section>

      <section class="showcase-panel">
        <SectionHeader :title="t('uiDna.heroVariants')" />
        <div v-for="variant in heroVariants" :key="variant" class="variant-block">
          <HeroSection :variant="variant" :title="variant" :description="t('uiDna.heroDescription')" :cta="t('actions.view')">
            <template #media><MediaPlaceholder type="hero" :label="variant" /></template>
          </HeroSection>
        </div>
      </section>

      <section class="showcase-panel">
        <SectionHeader :title="t('uiDna.homeSections')" :description="current.homepage.sections.join(' / ')" />
        <div class="quick-grid">
          <QuickActionCard v-for="section in validHomepageSections.slice(0, 12)" :key="section" :title="section" :description="t('uiDna.maintainedSection')" :action="t('actions.view')" />
        </div>
      </section>

      <section class="showcase-panel">
        <SectionHeader :title="t('uiDna.listingArchetypes')" :description="t('uiDna.sharedDataDescription')" />
        <FilterBar :search="search" :category="category" @update:search="search = $event" @update:category="category = $event" />
        <div v-for="variant in listingVariants" :key="variant" class="listing-demo listing-shell" :class="`listing-shell--${variant}`">
          <h3>{{ variant }}</h3>
          <div class="entity-grid">
            <EntityCard v-for="entity in demoEntities" :key="entity.id" :entity="entity" :variant="variant" />
          </div>
          <PaginationBar :page="1" :total="38" />
        </div>
      </section>

      <section class="showcase-panel">
        <SectionHeader :title="t('uiDna.authArchetypes')" :description="current.auth.archetype" />
        <div class="quick-grid">
          <article v-for="variant in authVariants" :key="variant.key" class="thin-card">
            <strong>{{ variant.key }}</strong>
            <p class="card-meta">{{ variant.description }}</p>
          </article>
        </div>
      </section>

      <section class="showcase-panel">
        <SectionHeader :title="t('uiDna.detailArchetypes')" />
        <div v-for="variant in detailVariants" :key="variant" class="detail-shell" :class="`detail-shell--${variant}`">
          <div class="detail-grid">
            <MediaPlaceholder type="venue" :label="variant" />
            <DetailSection :title="variant">
              <p>{{ t('uiDna.detailDescription') }}</p>
              <StatusBadge status="ACTIVE" tone="success" />
            </DetailSection>
          </div>
        </div>
      </section>

      <section class="showcase-panel">
        <SectionHeader :title="t('uiDna.dashboardArchetypes')" />
        <div v-for="variant in dashboardVariants" :key="variant" class="dashboard-shell" :class="`dashboard-shell--${variant}`">
          <h3>{{ variant }}</h3>
          <div class="metric-grid"><MetricCard :label="term('reservation', 'plural')" value="128" /><MetricCard :label="term('task', 'plural')" value="18" /><MetricCard :label="term('order', 'plural')" value="$9.4k" /></div>
          <div class="chart-placeholder">{{ dashboardSections[variant as keyof typeof dashboardSections].join(' / ') }}</div>
        </div>
      </section>

      <section class="showcase-panel">
        <SectionHeader :title="t('uiDna.dashboardCharts')" :description="t('uiDna.dashboardChartsDescription')" />
        <div class="dashboard-chart-grid">
          <DashboardChart
            v-for="chart in showcaseCharts"
            :key="`${selectedPreset}-${chart.key}`"
            :chart="chart"
            :class="{ 'dashboard-chart--wide': chart.sectionType === 'TREND_CHART' }"
          />
        </div>
      </section>

      <section class="showcase-panel">
        <SectionHeader :title="t('uiDna.states')" />
        <div class="state-grid"><LoadingState /><EmptyState /><ErrorState /></div>
      </section>
    </main>
  </div>
</template>
