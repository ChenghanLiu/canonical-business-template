<script setup lang="ts">
import { onMounted, reactive, ref } from 'vue'
import { ElMessage } from 'element-plus'
import { http } from '../../api/http'
import PageHeader from '../../components/ui/PageHeader.vue'
import EmptyState from '../../components/ui/EmptyState.vue'
import LoadingState from '../../components/ui/LoadingState.vue'
import ErrorState from '../../components/ui/ErrorState.vue'
import StatusBadge from '../../components/ui/StatusBadge.vue'
import { apiMessage, pageContent, shortDate } from '../../utils/presentation'
import EntityMediaEditor from '../../components/ui/EntityMediaEditor.vue'
import { listOwnedMedia, type MediaAsset } from '../../utils/media'
import { t } from '../../locales'
import { term } from '../../config/terminology'
const loading = ref(true)
const error = ref('')
const rows = ref<any[]>([])
const media = ref<Record<number, MediaAsset[]>>({})
const feedbackMediaEditor = ref<any>(null)
const form = reactive({ subject: '', message: '', imageUrl: '' })
async function load() {
  loading.value = true
  error.value = ''
  try {
    rows.value = pageContent((await http.get<any, any>('/api/feedback/mine')).data)
    const pairs = await Promise.all(rows.value.map(async (row) => [row.id, await listOwnedMedia('FEEDBACK', row.id, 'ATTACHMENT').catch(() => [])] as const))
    media.value = Object.fromEntries(pairs)
  }
  catch (e) { error.value = apiMessage(e) }
  finally { loading.value = false }
}
async function submit() {
  if (!form.subject || !form.message) return ElMessage.error(t('errors.badRequest'))
  try {
    const res = await http.post<any, any>('/api/feedback', form)
    if (feedbackMediaEditor.value?.uploadPending) await feedbackMediaEditor.value.uploadPending(res.data.id)
    ElMessage.success(t('actions.submit'))
    form.subject = ''
    form.message = ''
    await load()
  } catch (e) { ElMessage.error(apiMessage(e)) }
}
onMounted(load)
</script>
<template>
  <section>
    <PageHeader :title="term('feedback')" description="Create feedback, track status, and read staff replies." />
    <LoadingState v-if="loading" />
    <ErrorState v-else-if="error" :message="error" />
    <template v-else>
      <div class="split">
        <section class="form-card">
          <h2>{{ t('actions.create') }} {{ term('feedback') }}</h2>
          <el-form label-position="top">
            <el-form-item :label="t('admin.title')"><el-input v-model="form.subject" /></el-form-item>
            <el-form-item :label="t('admin.description')"><el-input v-model="form.message" type="textarea" rows="6" /></el-form-item>
            <EntityMediaEditor ref="feedbackMediaEditor" owner-type="FEEDBACK" slot-name="ATTACHMENT" :title="t('media.gallery')" :description="t('media.boundToRecord')" multiple />
            <el-button type="primary" @click="submit">{{ t('actions.submit') }}</el-button>
          </el-form>
        </section>
        <div class="activity-list">
          <article v-for="item in rows" :key="item.id" class="thin-card">
            <div class="row-between"><strong>{{ item.subject }}</strong><StatusBadge :status="item.status" /></div>
            <p>{{ item.message }}</p>
            <div v-if="media[item.id]?.length" class="media-gallery">
              <article v-for="asset in media[item.id]" :key="asset.id" class="media-tile"><img :src="asset.publicUrl" :alt="asset.altText || asset.originalName" /></article>
            </div>
            <p class="card-meta">{{ shortDate(item.createdAt) }}</p>
            <p v-if="item.reply"><strong>{{ t('actions.reply') }}:</strong> {{ item.reply }}</p>
          </article>
          <EmptyState v-if="!rows.length" :title="t('states.noData')" :description="t('states.emptyDescription')" />
        </div>
      </div>
    </template>
  </section>
</template>
