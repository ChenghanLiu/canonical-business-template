<script setup lang="ts">
import { ref } from 'vue'
import AppHeader from '@golden/AppHeader.vue'
import ProductEntry from '@compositions/ProductEntry.vue'
import ProductLanding from '@compositions/ProductLanding.vue'
import MediaBrowse from '@compositions/MediaBrowse.vue'
import ActiveWorkspace from '@compositions/ActiveWorkspace.vue'
import TwoPaneWorkspace from '@compositions/TwoPaneWorkspace.vue'
import OperationalDashboard from '@compositions/OperationalDashboard.vue'
import ManagementSurface from '@compositions/ManagementSurface.vue'
import PageHeader from '@golden/PageHeader.vue'
import StatusBadge from '@golden/StatusBadge.vue'
import EmptyState from '@golden/EmptyState.vue'
import { announcements, capabilities, charts, entries, localTime, media, quickActions, records, reservations, reviewWork, work } from './data'
const parameters = new URLSearchParams(location.search)
const page = parameters.get('page') || 'ProductLanding'
const state = parameters.get('state') || ''
const loading = state === 'loading', error = state === 'error' ? 'Example data could not be loaded.' : ''
const rows = state === 'empty' ? [] : entries
const requests = ref(state === 'empty' ? [] : [...records])
const managed = ref(state === 'empty' ? [] : entries.map(({ id, name, category, status }) => ({ id, name, category, status })))
const notice = ref('')
const taskRows = state === 'empty' ? [] : reservations.filter(row => state !== 'history-only' || !row.actionable)
const current = taskRows.filter(row => row.actionable), history = taskRows.filter(row => !row.actionable)
const instructionsFor = ref('')
const taskQuickActions = [{ id: 'TaskReservations', title: 'Your reservations', description: 'Current visits and previous records.', action: 'View reservations' }]
const groups = [{ title: 'Product', items: ['ProductLanding', 'MediaBrowse', 'ActiveWorkspace', 'TwoPaneWorkspace'].map(id => ({ label: id, path: '/?page=' + id, description: 'Local composition fixture' })) },
  { title: 'Management', items: ['OperationalDashboard', 'ManagementSurface', 'ProductEntry'].map(id => ({ label: id, path: '/?page=' + id, description: 'Local composition fixture' })) }]
function navigate(id: string) { location.assign('/?page=' + id) }
function save(row: { id?: string | number; name: string; category: string; status: string }) {
  const index = managed.value.findIndex(item => item.id === row.id)
  if (index < 0) managed.value.push({ ...row, id: 'local-' + managed.value.length })
  else managed.value[index] = { ...row, id: row.id! }
  notice.value = 'Record saved locally'
}
function submit(form: { subject: string; message: string }) {
  requests.value.unshift({ ...form, id: 'local-' + requests.value.length, status: 'Open', createdAt: 'Just now' })
  notice.value = 'Request added locally'
}
const queues = [{ name: 'Current work', items: work.map(item => ({ ...item, id: String(item.id) })) }, { name: 'Awaiting reply', items: records.filter(item => item.status === 'Open').map(item => ({ id: String(item.id), title: item.subject, status: item.status, updatedAt: item.createdAt })) }]
</script>
<template>
  <ProductEntry v-if="page === 'ProductEntry'" title="Atlas Workspace" subtitle="Collections, context and current work in one place." eyebrow="Atlas Workspace" statement="A clear view of your current work."
    :media-url="media.localPath" media-alt="Real street scene in Stuttgart, representative imagery" :error="error" :busy="loading" @submit="notice = 'Credentials emitted locally'">
    <template #accounts><div class="demo-accounts"><strong>Fixture account</strong><span>Local inputs only; no authentication service.</span><span v-if="notice" role="status">{{ notice }}</span></div></template>
  </ProductEntry>
  <div v-else class="app-shell">
    <AppHeader :groups="groups" />
    <main class="canvas" :class="{ 'canvas--admin': ['OperationalDashboard', 'ManagementSurface'].includes(page) }">
      <ProductLanding v-if="['ProductLanding', 'TaskLanding'].includes(page)" title="Atlas Workspace" description="Collections, context and current work in one place." eyebrow="Shared workspace" cta="Browse collections" :media="media" image-alt="Real street scene in Stuttgart, representative imagery"
        :quick-actions="page === 'TaskLanding' ? taskQuickActions : quickActions" :featured="rows.slice(0, 3)" :capabilities="capabilities" :announcements="announcements" footer="Atlas Workspace / Local fixture" :loading="loading" :error="error" @cta="navigate('MediaBrowse')" @action="navigate" @inspect="notice = $event.name" />
      <section v-else-if="page === 'TaskReservations'" class="task-reservations" data-task-fixture="reservations">
        <PageHeader title="Your reservations" />
        <section aria-labelledby="current-title" data-testid="current-reservations">
          <h2 id="current-title">Current reservations</h2>
          <article v-for="(item, index) in current" :key="item.id" class="task-current" :data-entity-id="item.id" :aria-current="index === 0 ? 'true' : undefined">
            <div class="row-between"><strong>{{ item.name }}</strong><StatusBadge :status="item.status" /></div>
            <time :datetime="item.at" data-testid="reservation-time">{{ localTime(item.at) }}</time>
            <el-button type="primary" @click="instructionsFor = item.id">View arrival instructions</el-button>
            <p v-if="instructionsFor === item.id" data-testid="arrival-instructions">{{ item.instructions }}</p>
          </article>
          <EmptyState v-if="!current.length" title="No current reservations" description="Your previous visits remain below. Browse collections to arrange a new visit." />
        </section>
        <section class="task-history" aria-labelledby="history-title" data-testid="reservation-history">
          <h2 id="history-title">History</h2>
          <el-table v-if="history.length" :data="history" class="data-table-v2" row-key="id">
            <el-table-column prop="name" label="Visit" />
            <el-table-column label="Status"><template #default="{ row }"><StatusBadge :status="row.status" /></template></el-table-column>
            <el-table-column label="Time"><template #default="{ row }"><time :datetime="row.at" data-testid="reservation-time">{{ localTime(row.at) }}</time></template></el-table-column>
          </el-table>
          <EmptyState v-else title="No previous visits" description="Completed or cancelled reservations will appear here." />
        </section>
      </section>
      <ActiveWorkspace v-else-if="page === 'TaskReview'" title="Review queue" :rows="reviewWork" @action="(item, action) => notice = item.title + ': ' + action + ' emitted locally'" />
      <MediaBrowse v-else-if="page === 'MediaBrowse'" title="Collections" description="Browse collections and supporting materials." :rows="rows" :loading="loading" :error="error" @inspect="notice = $event.name" />
      <ActiveWorkspace v-else-if="page === 'ActiveWorkspace'" description="Assigned work, details and previous observations." :rows="state === 'empty' ? [] : work" :loading="loading" :error="error" @action="notice = $event.title + ' action emitted'" />
      <TwoPaneWorkspace v-else-if="page === 'TwoPaneWorkspace'" description="Create a request and review its replies." :rows="requests" :loading="loading" :error="error" @submit="submit" />
      <OperationalDashboard v-else-if="page === 'OperationalDashboard'" description="Work queues and recent activity." :loading="loading" :error="error"
        :metrics="[{ label: 'Entries', value: entries.length }, { label: 'Current work', value: work.length }, { label: 'Open requests', value: 1 }, { label: 'Published guides', value: 1 }]"
        :queues="state === 'empty' ? [{ name: 'Current work', items: [] }] : queues" :distribution="[{ label: 'Open', count: 1 }, { label: 'Replied', count: 1 }]" :charts="state === 'empty' ? [] : charts" @open="notice = $event" />
      <ManagementSurface v-else-if="page === 'ManagementSurface'" title="Reference management" description="Maintain names, categories and published state." :rows="managed" :statuses="['Available', 'Published', 'Draft']" :loading="loading" :error="error" @save="save" @remove="managed = managed.filter(item => item.id !== $event.id)" />
      <p v-if="notice" role="status">{{ notice }}</p>
    </main>
  </div>
</template>
<style scoped>
.task-current { display: grid; justify-items: start; gap: 12px; padding: 16px 0; border-bottom: 1px solid var(--ui-border); }
.task-current .row-between { width: 100%; }
.task-history { margin-top: 24px; }
</style>
