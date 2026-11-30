<script setup lang="ts">
import { computed, nextTick, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import {
  ArcElement,
  BarController,
  BarElement,
  CategoryScale,
  Chart,
  DoughnutController,
  Filler,
  Legend,
  LineController,
  LineElement,
  LinearScale,
  PointElement,
  Tooltip,
  type ChartConfiguration
} from 'chart.js'
import EmptyState from '../ui/EmptyState.vue'
import ErrorState from '../ui/ErrorState.vue'
import LoadingState from '../ui/LoadingState.vue'
import { appLocale, t } from '../../locales'
import { money } from '../../utils/presentation'

Chart.register(LineController, BarController, DoughnutController, CategoryScale, LinearScale, PointElement, LineElement, BarElement, ArcElement, Tooltip, Legend, Filler)

export type DashboardChartPoint = {
  key: string
  labelKey?: string | null
  label: string
  value: number | string
}

export type DashboardChartSeries = {
  key: string
  nameKey?: string | null
  name?: string | null
  values: Array<number | string>
}

export type DashboardChartView = {
  key: string
  sectionType: 'TREND_CHART' | 'COMPARISON_CHART' | 'DISTRIBUTION_CHART'
  visualType: 'LINE' | 'BAR' | 'DOUGHNUT'
  metric: string
  source: string
  titleKey: string
  descriptionKey?: string | null
  xLabelKey?: string | null
  yLabelKey?: string | null
  labels: string[]
  series: DashboardChartSeries[]
  data: DashboardChartPoint[]
  empty: boolean
}

const props = defineProps<{
  chart?: DashboardChartView
  loading?: boolean
  error?: string
}>()

const canvas = ref<HTMLCanvasElement>()
let instance: Chart | null = null

const chartTitle = computed(() => props.chart ? t(props.chart.titleKey, props.chart.key) : '')
const description = computed(() => props.chart?.descriptionKey ? t(props.chart.descriptionKey, '') : '')
const summaryRows = computed(() => {
  const chart = props.chart
  if (!chart) return []
  if (chart.data?.length) return chart.data.map(point => ({ label: label(point.labelKey, point.label), value: formatValue(point.value) }))
  const values = chart.series?.[0]?.values || []
  return chart.labels.map((item, index) => ({ label: item, value: formatValue(values[index] ?? 0) }))
})

function label(key?: string | null, fallback?: string | null) {
  if (key) return t(key, fallback || key)
  const raw = fallback || ''
  if (appLocale !== 'en-US' && /^[A-Za-z][A-Za-z0-9 _-]*$/.test(raw)) return t('dashboard.analytics.genericCategory')
  return raw
}

function numberValue(value: unknown) {
  const parsed = Number(value ?? 0)
  return Number.isFinite(parsed) ? parsed : 0
}

function formatValue(value: unknown) {
  if (props.chart?.metric?.includes('AMOUNT')) return money(value)
  return new Intl.NumberFormat(appLocale).format(numberValue(value))
}

function palette() {
  const root = getComputedStyle(document.documentElement)
  return [
    root.getPropertyValue('--ui-primary').trim() || '#2454a6',
    root.getPropertyValue('--ui-accent').trim() || '#2b8fb8',
    root.getPropertyValue('--ui-success').trim() || '#16805c',
    root.getPropertyValue('--ui-warning').trim() || '#a76416',
    root.getPropertyValue('--ui-info').trim() || '#556b8e',
    root.getPropertyValue('--ui-danger').trim() || '#b63c3c'
  ]
}

function cssColor(name: string, fallback: string) {
  return getComputedStyle(document.documentElement).getPropertyValue(name).trim() || fallback
}

function destroy() {
  instance?.destroy()
  instance = null
}

async function render() {
  await nextTick()
  const chart = props.chart
  if (!canvas.value || !chart || chart.empty) {
    destroy()
    return
  }
  destroy()
  const colors = palette()
  const text = cssColor('--ui-text', '#172033')
  const grid = cssColor('--ui-border', '#d6e0ec')
  const values = chart.data?.length ? chart.data.map(point => numberValue(point.value)) : (chart.series?.[0]?.values || []).map(numberValue)
  const labels = chart.data?.length ? chart.data.map(point => label(point.labelKey, point.label)) : chart.labels
  const datasets = chart.visualType === 'LINE'
    ? chart.series.map((series, index) => ({
        label: label(series.nameKey, series.name || series.key),
        data: series.values.map(numberValue),
        borderColor: colors[index % colors.length],
        backgroundColor: `${colors[index % colors.length]}24`,
        fill: true,
        tension: 0.32,
        pointRadius: 3
      }))
    : [{
        label: label(chart.series?.[0]?.nameKey, chart.series?.[0]?.name || chartTitle.value),
        data: values,
        borderWidth: chart.visualType === 'DOUGHNUT' ? 0 : 1,
        borderColor: colors[0],
        backgroundColor: chart.visualType === 'DOUGHNUT' ? labels.map((_, index) => colors[index % colors.length]) : `${colors[0]}cc`
      }]
  const config: ChartConfiguration = {
    type: chart.visualType === 'DOUGHNUT' ? 'doughnut' : chart.visualType === 'BAR' ? 'bar' : 'line',
    data: { labels, datasets },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: { display: true, position: 'bottom', labels: { color: text, boxWidth: 12, usePointStyle: true } },
        tooltip: { callbacks: { label: (context) => {
          const parsed = context.parsed as number | { y?: number }
          const value = typeof parsed === 'number' ? parsed : parsed.y
          return `${context.dataset.label}: ${formatValue(value)}`
        } } }
      },
      scales: chart.visualType === 'DOUGHNUT' ? {} : {
        x: { grid: { display: false }, ticks: { color: text }, title: { display: Boolean(chart.xLabelKey), text: label(chart.xLabelKey), color: text } },
        y: { beginAtZero: true, grid: { color: grid }, ticks: { color: text }, title: { display: Boolean(chart.yLabelKey), text: label(chart.yLabelKey), color: text } }
      }
    }
  }
  instance = new Chart(canvas.value, config)
}

onMounted(render)
watch(() => props.chart, render, { deep: true })
onBeforeUnmount(destroy)
</script>

<template>
  <section class="dashboard-chart" :class="`dashboard-chart--${chart?.sectionType || 'empty'}`">
    <LoadingState v-if="loading" />
    <ErrorState v-else-if="error" :message="error" />
    <EmptyState v-else-if="!chart || chart.empty" :title="t('dashboard.analytics.empty')" :description="t('dashboard.analytics.emptyDescription')" />
    <template v-else>
      <header class="dashboard-chart__header">
        <div>
          <p class="eyebrow">{{ t(`dashboard.analytics.sources.${chart.source}`, chart.source) }}</p>
          <h2>{{ chartTitle }}</h2>
          <p v-if="description" class="card-meta">{{ description }}</p>
        </div>
      </header>
      <div class="dashboard-chart__canvas">
        <canvas ref="canvas"></canvas>
      </div>
      <dl class="dashboard-chart__summary">
        <div v-for="row in summaryRows.slice(0, 6)" :key="row.label" class="dashboard-chart__summary-row">
          <dt>{{ row.label }}</dt>
          <dd>{{ row.value }}</dd>
        </div>
      </dl>
    </template>
  </section>
</template>

<style scoped>
.dashboard-chart {
  min-width: 0;
  min-height: 360px;
  border: 1px solid var(--ui-border);
  border-radius: var(--ui-radius-card);
  background: var(--ui-surface);
  padding: 20px;
  box-shadow: var(--ui-shadow-card);
}

.dashboard-chart__header {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 16px;
  margin-bottom: 16px;
}

.dashboard-chart__header h2 {
  margin: 3px 0 0;
  font-size: 1.05rem;
}

.dashboard-chart__canvas {
  position: relative;
  width: 100%;
  height: 260px;
}

.dashboard-chart__summary {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(120px, 1fr));
  gap: 8px 14px;
  margin: 16px 0 0;
}

.dashboard-chart__summary-row {
  min-width: 0;
  padding-top: 8px;
  border-top: 1px solid var(--ui-border);
}

.dashboard-chart__summary dt {
  color: var(--ui-text-muted);
  font-size: 0.78rem;
}

.dashboard-chart__summary dd {
  margin: 3px 0 0;
  font-weight: 700;
}

@media (max-width: 700px) {
  .dashboard-chart {
    min-height: 320px;
    padding: 16px;
  }

  .dashboard-chart__canvas {
    height: 220px;
  }
}
</style>
