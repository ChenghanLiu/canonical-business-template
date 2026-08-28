<script setup lang="ts">
import { onMounted, reactive, ref } from 'vue'
import { ElMessage } from 'element-plus'
import { http } from '../../api/http'
import PageHeader from '../../components/ui/PageHeader.vue'
import ImageUploader from '../../components/ui/ImageUploader.vue'
import MediaGallery from '../../components/ui/MediaGallery.vue'
import SortableMediaList from '../../components/ui/SortableMediaList.vue'
import LoadingState from '../../components/ui/LoadingState.vue'
import ErrorState from '../../components/ui/ErrorState.vue'
import EmptyState from '../../components/ui/EmptyState.vue'
import { apiMessage, pageContent } from '../../utils/presentation'
import { listLibraryMedia } from '../../utils/media'
import { t } from '../../locales'
const items = ref<any[]>([])
const loading = ref(true)
const error = ref('')
const meta = reactive({ altText: '', caption: '', ownerType: 'global', ownerId: 1, slotName: 'library' })
const filters = reactive({ ownerType: '', ownerId: undefined as number | undefined, slotName: '' })
async function load() {
  loading.value = true
  error.value = ''
  try {
    items.value = (await listLibraryMedia({
      ...(filters.ownerType ? { ownerType: filters.ownerType } : {}),
      ...(filters.ownerId ? { ownerId: filters.ownerId } : {}),
      ...(filters.slotName ? { slotName: filters.slotName } : {})
    })).sort((a: any, b: any) => String(a.ownerType || '').localeCompare(String(b.ownerType || '')) || a.sortOrder - b.sortOrder)
  }
  catch (e) { error.value = apiMessage(e) }
  finally { loading.value = false }
}
async function update(item: any, patch: any) {
  try {
    await http.put(`/api/media/${item.id}`, { ...item, ...patch })
    await load()
  } catch (e) { ElMessage.error(apiMessage(e)) }
}
async function remove(item: any) {
  try {
    await http.delete(`/api/media/${item.id}`)
    ElMessage.success(t('media.removed'))
    await load()
  } catch (e) { ElMessage.error(apiMessage(e)) }
}
async function reorder(next: any[]) {
  items.value = next
  await Promise.all(next.map((item) => http.put(`/api/media/${item.id}`, item)))
  await load()
}
async function uploaded(asset: any) {
  await update(asset, meta)
  ElMessage.success(t('media.uploadSuccessful'))
}
onMounted(load)
function ownerLabel(item: any) {
  if (!item.ownerType || !item.ownerId) return t('media.library')
  return `${item.ownerType.replaceAll('_', ' ')} #${item.ownerId} · ${item.slotName || 'GENERAL'}`
}
</script>
<template>
  <section>
    <PageHeader :title="t('media.library')" :description="t('admin.mediaDescription')" />
    <section class="form-card">
      <h2>{{ t('actions.filter') }}</h2>
      <el-form class="demo-form" label-position="top">
        <el-form-item :label="t('admin.ownerType')"><el-input v-model="filters.ownerType" placeholder="RESOURCE, BANNER, USER..." /></el-form-item>
        <el-form-item :label="t('admin.ownerId')"><el-input-number v-model="filters.ownerId" :min="1" /></el-form-item>
        <el-form-item :label="t('admin.slot')"><el-input v-model="filters.slotName" placeholder="COVER, GALLERY, IMAGE..." /></el-form-item>
      </el-form>
      <el-button type="primary" @click="load">{{ t('actions.apply') }}</el-button>
      <el-button @click="filters.ownerType=''; filters.ownerId=undefined; filters.slotName=''; load()">{{ t('actions.reset') }}</el-button>
    </section>
    <section class="form-card">
      <h2>{{ t('media.uploadImage') }}</h2>
      <el-form class="demo-form" label-position="top">
        <el-form-item :label="t('media.altText')"><el-input v-model="meta.altText" /></el-form-item>
        <el-form-item :label="t('media.caption')"><el-input v-model="meta.caption" /></el-form-item>
        <el-form-item :label="t('admin.ownerType')"><el-input v-model="meta.ownerType" /></el-form-item>
        <el-form-item :label="t('admin.slotName')"><el-input v-model="meta.slotName" /></el-form-item>
      </el-form>
      <ImageUploader @uploaded="uploaded" />
    </section>
    <LoadingState v-if="loading" />
    <ErrorState v-else-if="error" :message="error" />
    <template v-else>
      <div v-if="items.length" class="activity-list">
        <article v-for="item in items" :key="item.id" class="thin-card">
          <div class="row-between"><strong>{{ item.caption || item.originalName }}</strong><span>{{ ownerLabel(item) }}</span></div>
          <p>{{ item.mimeType }} · {{ item.fileSize }} bytes · {{ item.cover ? t('media.cover') : t('media.order') }}</p>
        </article>
      </div>
      <MediaGallery :items="items" @remove="remove" @cover="(item) => update(item, { cover: true })" />
      <SortableMediaList :items="items" @reorder="reorder" />
      <EmptyState v-if="!items.length" :title="t('media.noMedia')" :description="t('media.noMediaDescription')" />
    </template>
  </section>
</template>
