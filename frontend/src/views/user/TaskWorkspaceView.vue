<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { ElMessage } from 'element-plus'
import { http } from '../../api/http'
import PageHeader from '../../components/ui/PageHeader.vue'
import StatusBadge from '../../components/ui/StatusBadge.vue'
import EmptyState from '../../components/ui/EmptyState.vue'
import LoadingState from '../../components/ui/LoadingState.vue'
import ErrorState from '../../components/ui/ErrorState.vue'
import EntityMediaEditor from '../../components/ui/EntityMediaEditor.vue'
import { apiMessage, pageContent } from '../../utils/presentation'
import { t } from '../../locales'
import { term } from '../../config/terminology'

const tasks = ref<any[]>([])
const selected = ref<any | null>(null)
const note = ref('')
const loading = ref(true)
const error = ref('')

async function load() {
  loading.value = true
  try {
    const res = await http.get<any, any>('/api/tasks/mine')
    tasks.value = pageContent(res.data)
    selected.value = selected.value ? tasks.value.find((t) => t.id === selected.value.id) || null : tasks.value[0] || null
  } catch (e) { error.value = apiMessage(e) }
  finally { loading.value = false }
}
async function action(path: string, body?: any) {
  if (!selected.value) return
  try { await http.post(`/api/tasks/${selected.value.id}/${path}`, body || {}); ElMessage.success(t('actions.update')); note.value = ''; await load() }
  catch (e) { ElMessage.error(apiMessage(e)) }
}
onMounted(load)
</script>

<template>
  <section>
    <PageHeader :title="t('dashboard.myTasks')" description="Operational workspace for assigned work, notes, issues, media, and lifecycle actions." />
    <LoadingState v-if="loading" />
    <ErrorState v-else-if="error" :message="error" />
    <div v-else class="split-grid">
      <div class="content-grid">
        <article v-for="task in tasks" :key="task.id" class="thin-card" @click="selected = task">
          <div class="row-between"><strong>{{ task.title }}</strong><StatusBadge :status="task.status" /></div>
          <p>{{ task.description || task.type }}</p>
          <small>{{ task.priority }}</small>
        </article>
        <EmptyState v-if="!tasks.length" :title="t('states.noData')" :description="t('states.emptyDescription')" />
      </div>
      <section v-if="selected" class="chart-panel">
        <div class="row-between"><h2>{{ selected.title }}</h2><StatusBadge :status="selected.status" /></div>
        <p>{{ selected.description || t('common.notSet') }}</p>
        <div class="button-row">
          <el-button :disabled="selected.status !== 'PENDING' && selected.status !== 'ISSUE_REPORTED'" @click="action('start')">{{ t('actions.start') }}</el-button>
          <el-button :disabled="selected.status === 'COMPLETED' || selected.status === 'CANCELLED'" @click="action('issue', { note: note || 'Issue reported' })">{{ t('status.ISSUE_REPORTED') }}</el-button>
          <el-button type="primary" :disabled="selected.status !== 'IN_PROGRESS' && selected.status !== 'ISSUE_REPORTED'" @click="action('complete')">{{ t('actions.complete') }}</el-button>
        </div>
        <el-input v-model="note" type="textarea" rows="3" :placeholder="t('actions.add')" />
        <el-button @click="action('notes', { note })">{{ t('actions.add') }}</el-button>
        <EntityMediaEditor owner-type="TASK" :owner-id="selected.id" slot-name="ATTACHMENT" :title="`${term('task')} ${t('media.gallery')}`" multiple />
      </section>
    </div>
  </section>
</template>
