<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { http } from '../../api/http'
import PageHeader from '../../components/ui/PageHeader.vue'
import MetricCard from '../../components/ui/MetricCard.vue'
import StatusBadge from '../../components/ui/StatusBadge.vue'
import LoadingState from '../../components/ui/LoadingState.vue'
import ErrorState from '../../components/ui/ErrorState.vue'
import EmptyState from '../../components/ui/EmptyState.vue'
import DashboardChart, { type DashboardChartView } from '../../components/dashboard/DashboardChart.vue'
import { apiMessage, labelize, money, shortDate } from '../../utils/presentation'
import { t } from '../../locales'
import { activeUiDna, dashboardSections } from '../../config/uiDna'
import { useAuthStore } from '../../stores/auth'
import { canSurface } from '../../config/surfacePolicy'

const auth = useAuthStore()
const stats = ref<Record<string, any>>({})
const loading = ref(true)
const error = ref('')
const tab = ref('overview')
const metrics = computed(() => stats.value.metrics || {})
const queues = computed(() => stats.value.queues || {})
const distribution = computed(() => stats.value.statusDistribution || {})
const personal = computed(() => stats.value.personalWorkspace || {})
const account = computed(() => stats.value.accountCenter || {})
const analyticsCharts = computed<DashboardChartView[]>(() => stats.value.analytics?.charts || [])
const dna = activeUiDna
const archetype = computed(() => dna.dashboard.admin)
const sections = computed(() => dashboardSections[archetype.value])
const executiveCharts = computed(() => analyticsCharts.value.filter(chart => sections.value.includes(chart.sectionType)))
const queueNames = computed(() => archetype.value === 'OPERATIONAL' ? ['reservations','tasks','reviews','feedback'] : ['tasks','reservations','orders'])
const showOperational = computed(() => canSurface(auth, 'operations.workspace.view'))
const showPersonal = computed(() => canSurface(auth, 'task.execute.assigned'))
const showAccount = computed(() => canSurface(auth, 'account.center.view'))
function metricValue(key: string, value: unknown) { return key === 'paidRevenue' ? money(value) : String(value ?? 0) }
function rowTitle(row: any) { return row.title || row.name || row.orderNumber || row.subject || row.resource?.name || `${t('admin.id')} #${row.id}` }
function rowStatus(row: any) { return row.status || row.businessStatus || row.paymentStatus || (row.read === false ? 'UNREAD' : 'OPEN') }
function countLabel(count: number, unit = t('common.items')) { return `${count || 0} ${unit}` }
onMounted(async () => {
  try { stats.value = (await http.get<any, any>('/api/admin/dashboard')).data }
  catch (e) { error.value = apiMessage(e) }
  finally { loading.value = false }
})
</script>

<template>
  <section>
    <PageHeader :title="t('dashboard.title')" :description="t('dashboard.description')" />
    <LoadingState v-if="loading" />
    <ErrorState v-else-if="error" :message="error" />
    <template v-else>
      <section class="dashboard-shell" :class="`dashboard-shell--${archetype}`">
        <div v-if="sections.includes('KPI_STRIP')" class="metric-grid">
          <MetricCard v-for="(value, key) in metrics" :key="key" :label="labelize(key)" :value="metricValue(String(key), value)" />
        </div>

        <div v-if="archetype === 'EXECUTIVE' && executiveCharts.length" class="dashboard-chart-grid">
          <DashboardChart
            v-for="chart in executiveCharts"
            :key="chart.key"
            :chart="chart"
            :class="{ 'dashboard-chart--wide': chart.sectionType === 'TREND_CHART' }"
          />
        </div>
        <EmptyState
          v-else-if="archetype === 'EXECUTIVE'"
          :title="t('dashboard.analytics.empty')"
          :description="t('dashboard.analytics.emptyDescription')"
        />

        <div v-if="archetype === 'OPERATIONAL' && showOperational" class="dashboard-board">
          <section class="dashboard-lane">
            <div class="row-between"><h2>{{ t('dashboard.operational') }}</h2><StatusBadge :status="t('dashboard.review')" tone="warning" /></div>
            <article v-for="name in queueNames" :key="name" class="thin-card">
              <div class="row-between"><strong>{{ labelize(name) }}</strong><StatusBadge :status="countLabel(queues[name]?.length)" tone="info" /></div>
              <p class="card-meta">{{ t('dashboard.queueEmptyDescription') }}</p>
            </article>
          </section>
          <section class="dashboard-lane">
            <h2>{{ t('dashboard.statusDistribution') }}</h2>
            <div class="status-stack">
              <article v-for="(items, group) in distribution" :key="group" class="thin-card">
                <strong>{{ labelize(group) }}</strong>
                <div class="status-row" v-for="(count, status) in items" :key="status"><span>{{ labelize(status) }}</span><StatusBadge :status="String(count)" tone="info" /></div>
              </article>
            </div>
          </section>
        </div>

        <div v-else-if="archetype === 'PERSONAL_WORKSPACE' && showPersonal" class="dashboard-grid">
          <section v-for="name in ['myTasks','myReservations','myOrders']" :key="name" class="chart-panel">
            <div class="row-between"><h2>{{ labelize(name) }}</h2><StatusBadge :status="countLabel(personal[name]?.length)" tone="info" /></div>
            <article v-for="row in personal[name] || []" :key="row.id" class="thin-card">
              <div class="row-between"><strong>{{ rowTitle(row) }}</strong><StatusBadge :status="rowStatus(row)" /></div>
              <p class="card-meta">{{ shortDate(row.updatedAt || row.createdAt || row.startTime) }}</p>
            </article>
            <EmptyState v-if="!(personal[name] || []).length" :title="t('dashboard.nothingAssigned')" :description="t('dashboard.nothingAssignedDescription')" />
          </section>
        </div>

        <div v-else-if="archetype === 'ACCOUNT_CENTER' && showAccount" class="dashboard-grid">
          <section class="chart-panel">
            <h2>{{ t('dashboard.profile') }}</h2>
            <p><strong>{{ account.profile?.displayName }}</strong></p>
            <p class="card-meta">{{ account.profile?.email }}</p>
          </section>
          <section class="chart-panel">
            <div class="row-between"><h2>{{ t('dashboard.walletLedger') }}</h2><StatusBadge :status="countLabel(account.walletTransactions?.length)" tone="info" /></div>
            <article v-for="tx in account.walletTransactions || []" :key="tx.id" class="thin-card">
              <div class="row-between"><strong>{{ tx.type }}</strong><span>{{ money(tx.amount) }}</span></div>
              <p class="card-meta">{{ tx.note }}</p>
            </article>
          </section>
        </div>

        <template v-else>
          <div class="dashboard-grid">
            <section class="chart-panel">
              <div class="row-between"><h2>{{ t('dashboard.statusDistribution') }}</h2><StatusBadge status="LIVE" tone="success" /></div>
              <div class="status-stack">
                <article v-for="(items, group) in distribution" :key="group" class="thin-card">
                  <strong>{{ labelize(group) }}</strong>
                  <div class="status-row" v-for="(count, status) in items" :key="status">
                    <span>{{ labelize(status) }}</span>
                    <StatusBadge :status="String(count)" tone="info" />
                  </div>
                </article>
              </div>
            </section>
            <section class="chart-panel">
              <div class="row-between"><h2>{{ t('dashboard.alerts') }}</h2><StatusBadge :status="t('dashboard.review')" tone="warning" /></div>
              <article v-for="alert in stats.alerts || []" :key="alert.label" class="thin-card">
                <div class="row-between"><strong>{{ labelize(alert.label) }}</strong><StatusBadge :status="String(alert.count)" /></div>
              </article>
            </section>
          </div>
        </template>
      </section>

      <el-tabs v-model="tab" class="dashboard-tabs">
        <el-tab-pane :label="t('dashboard.overview')" name="overview">
          <div class="metric-grid">
            <MetricCard v-for="(value, key) in metrics" :key="key" :label="labelize(key)" :value="metricValue(String(key), value)" />
          </div>
          <div class="dashboard-grid">
            <section class="chart-panel">
              <div class="row-between"><h2>{{ t('dashboard.statusDistribution') }}</h2><StatusBadge status="LIVE" tone="success" /></div>
              <div class="status-stack">
                <article v-for="(items, group) in distribution" :key="group" class="thin-card">
                  <strong>{{ labelize(group) }}</strong>
                  <div class="status-row" v-for="(count, status) in items" :key="status">
                    <span>{{ labelize(status) }}</span>
                    <StatusBadge :status="String(count)" tone="info" />
                  </div>
                </article>
              </div>
            </section>
            <section class="chart-panel">
              <div class="row-between"><h2>{{ t('dashboard.alerts') }}</h2><StatusBadge :status="t('dashboard.review')" tone="warning" /></div>
              <article v-for="alert in stats.alerts || []" :key="alert.label" class="thin-card">
                <div class="row-between"><strong>{{ labelize(alert.label) }}</strong><StatusBadge :status="String(alert.count)" /></div>
              </article>
            </section>
          </div>
        </el-tab-pane>

        <el-tab-pane v-if="showOperational" :label="t('dashboard.operational')" name="operational">
          <div class="dashboard-grid">
            <section v-for="name in ['reservations','tasks','reviews','feedback']" :key="name" class="chart-panel">
              <div class="row-between"><h2>{{ labelize(name) }}</h2><StatusBadge :status="countLabel(queues[name]?.length)" tone="info" /></div>
              <article v-for="row in queues[name] || []" :key="row.id" class="thin-card">
                <div class="row-between"><strong>{{ rowTitle(row) }}</strong><StatusBadge :status="rowStatus(row)" /></div>
                <p class="card-meta">{{ shortDate(row.updatedAt || row.createdAt || row.startTime) }}</p>
              </article>
              <EmptyState v-if="!(queues[name] || []).length" :title="t('dashboard.queueEmpty')" :description="t('dashboard.queueEmptyDescription')" />
            </section>
          </div>
        </el-tab-pane>

        <el-tab-pane v-if="showPersonal" :label="t('dashboard.personalWorkspace')" name="personal">
          <div class="dashboard-grid">
            <section v-for="name in ['myTasks','myReservations','myOrders']" :key="name" class="chart-panel">
              <div class="row-between"><h2>{{ labelize(name) }}</h2><StatusBadge :status="countLabel(personal[name]?.length)" tone="info" /></div>
              <article v-for="row in personal[name] || []" :key="row.id" class="thin-card">
                <div class="row-between"><strong>{{ rowTitle(row) }}</strong><StatusBadge :status="rowStatus(row)" /></div>
                <p class="card-meta">{{ shortDate(row.updatedAt || row.createdAt || row.startTime) }}</p>
              </article>
              <EmptyState v-if="!(personal[name] || []).length" :title="t('dashboard.nothingAssigned')" :description="t('dashboard.nothingAssignedDescription')" />
            </section>
          </div>
        </el-tab-pane>

        <el-tab-pane v-if="showAccount" :label="t('dashboard.accountCenter')" name="account">
          <div class="dashboard-grid">
            <section class="chart-panel">
              <h2>{{ t('dashboard.profile') }}</h2>
              <p><strong>{{ account.profile?.displayName }}</strong></p>
              <p class="card-meta">{{ account.profile?.email }}</p>
            </section>
            <section class="chart-panel">
              <div class="row-between"><h2>{{ t('dashboard.reviews') }}</h2><StatusBadge :status="countLabel(account.reviews?.length)" tone="info" /></div>
              <article v-for="review in account.reviews || []" :key="review.id" class="thin-card">
                <div class="row-between"><strong>{{ review.targetType }} #{{ review.targetId }}</strong><StatusBadge :status="review.status" /></div>
                <el-rate :model-value="review.rating" disabled />
              </article>
              <EmptyState v-if="!(account.reviews || []).length" :title="t('dashboard.noReviewActivity')" :description="t('dashboard.noReviewActivityDescription')" />
            </section>
            <section class="chart-panel">
              <div class="row-between"><h2>{{ t('dashboard.walletLedger') }}</h2><StatusBadge :status="countLabel(account.walletTransactions?.length)" tone="info" /></div>
              <article v-for="tx in account.walletTransactions || []" :key="tx.id" class="thin-card">
                <div class="row-between"><strong>{{ tx.type }}</strong><span>{{ money(tx.amount) }}</span></div>
                <p class="card-meta">{{ tx.note }}</p>
              </article>
              <EmptyState v-if="!(account.walletTransactions || []).length" :title="t('dashboard.noLedgerActivity')" :description="t('dashboard.noLedgerActivityDescription')" />
            </section>
          </div>
        </el-tab-pane>
      </el-tabs>
    </template>
  </section>
</template>
