<script setup lang="ts">
import { computed, onMounted, reactive, ref, watch } from 'vue'
import { ElMessage } from 'element-plus'
import { UploadFilled } from '@element-plus/icons-vue'
import { http } from '../../api/http'
import { apiMessage } from '../../utils/presentation'
import { listOwnedMedia, type MediaAsset, uploadMedia } from '../../utils/media'
import { t } from '../../locales'
import EmptyState from './EmptyState.vue'
import MediaPlaceholder from './MediaPlaceholder.vue'

const props = withDefaults(defineProps<{
  ownerType: string
  ownerId?: number | null
  slotName: string
  title?: string
  description?: string
  multiple?: boolean
  readonly?: boolean
  coverable?: boolean
}>(), { multiple: false, readonly: false, coverable: false })
const emit = defineEmits<{ changed: [items: MediaAsset[]] }>()

const items = ref<MediaAsset[]>([])
const pending = ref<{ file: File; url: string }[]>([])
const loading = ref(false)
const uploading = ref(false)
const meta = reactive({ altText: '', caption: '' })
const normalizedTitle = computed(() => props.title || t('media.library'))

async function load() {
  if (!props.ownerId) { items.value = []; return }
  loading.value = true
  try {
    items.value = (await listOwnedMedia(props.ownerType, props.ownerId, props.slotName)).sort((a, b) => a.sortOrder - b.sortOrder)
    emit('changed', items.value)
  } catch (e) {
    ElMessage.error(apiMessage(e))
  } finally {
    loading.value = false
  }
}
async function uploadFile(file: File, ownerId = props.ownerId) {
  if (!ownerId) {
    if (!props.multiple) pending.value.forEach((entry) => URL.revokeObjectURL(entry.url))
    if (!props.multiple) pending.value = []
    pending.value.push({ file, url: URL.createObjectURL(file) })
    return
  }
  uploading.value = true
  try {
    await uploadMedia(file, props.ownerType, ownerId, props.slotName, meta)
    meta.altText = ''
    meta.caption = ''
    await load()
  } catch (e) {
    ElMessage.error(apiMessage(e))
  } finally {
    uploading.value = false
  }
}
async function selectFile(uploadFileInfo: any) {
  const file = uploadFileInfo.raw || uploadFileInfo.file || uploadFileInfo
  if (file) await uploadFile(file)
}
async function uploadPending(ownerId: number) {
  for (const entry of pending.value) await uploadFile(entry.file, ownerId)
  pending.value.forEach((entry) => URL.revokeObjectURL(entry.url))
  pending.value = []
  await load()
}
async function remove(item: MediaAsset) {
  try {
    await http.delete(`/api/media/${item.id}`)
    ElMessage.success(t('media.removed'))
    await load()
  } catch (e) { ElMessage.error(apiMessage(e)) }
}
function removePending(index: number) {
  URL.revokeObjectURL(pending.value[index].url)
  pending.value.splice(index, 1)
}
async function move(index: number, offset: number) {
  const next = [...items.value]
  const target = index + offset
  if (target < 0 || target >= next.length) return
  const [item] = next.splice(index, 1)
  next.splice(target, 0, item)
  items.value = next
  await Promise.all(next.map((entry, sortOrder) => http.put(`/api/media/${entry.id}`, { ...entry, sortOrder })))
  await load()
}
async function setCover(item: MediaAsset) {
  try {
    await http.put(`/api/media/${item.id}`, { ...item, cover: true })
    await load()
  } catch (e) { ElMessage.error(apiMessage(e)) }
}

watch(() => [props.ownerType, props.ownerId, props.slotName], load)
onMounted(load)
defineExpose({ uploadPending, load, items, pending })
</script>

<template>
  <section class="entity-media-editor">
    <div class="section-header">
      <div>
        <h2>{{ normalizedTitle }}</h2>
        <p v-if="description">{{ description }}</p>
      </div>
    </div>
    <el-form v-if="!readonly" class="demo-form" label-position="top">
      <el-form-item :label="t('media.altText')"><el-input v-model="meta.altText" /></el-form-item>
      <el-form-item :label="t('media.caption')"><el-input v-model="meta.caption" /></el-form-item>
    </el-form>
    <el-upload
      v-if="!readonly"
      class="image-uploader"
      drag
      :auto-upload="false"
      :show-file-list="false"
      :multiple="multiple"
      accept="image/jpeg,image/png,image/webp,image/gif"
      :on-change="selectFile"
    >
      <el-icon><UploadFilled /></el-icon>
      <strong>{{ uploading ? t('states.loading') : ownerId ? t('media.dropHere') : t('media.selectAfterSave') }}</strong>
      <span>{{ ownerId ? t('media.boundToRecord') : t('media.saveFirst') }}</span>
    </el-upload>
    <div v-if="pending.length" class="media-gallery">
      <article v-for="(entry, index) in pending" :key="entry.url" class="media-tile">
        <img :src="entry.url" :alt="entry.file.name" />
        <div><strong>{{ entry.file.name }}</strong><span>{{ t('media.pendingUpload') }}</span></div>
        <div v-if="!readonly" class="tile-actions"><el-button size="small" type="danger" @click="removePending(index)">{{ t('actions.remove') }}</el-button></div>
      </article>
    </div>
    <div v-if="items.length" class="media-gallery" :aria-busy="loading">
      <article v-for="(item, index) in items" :key="item.id" class="media-tile">
        <img v-if="item.mimeType?.startsWith('image/')" :src="item.publicUrl" :alt="item.altText || item.originalName" />
        <MediaPlaceholder v-else type="gallery" :label="item.originalName" />
        <div><strong>{{ item.caption || item.originalName }}</strong><span>{{ item.slotName }} · {{ item.cover ? t('media.cover') : `${t('media.order')} ${item.sortOrder}` }}</span></div>
        <div v-if="!readonly" class="tile-actions">
          <el-button v-if="multiple" size="small" :disabled="index === 0" @click="move(index, -1)">{{ t('media.moveUp') }}</el-button>
          <el-button v-if="multiple" size="small" :disabled="index === items.length - 1" @click="move(index, 1)">{{ t('media.moveDown') }}</el-button>
          <el-button v-if="coverable" size="small" @click="setCover(item)">{{ t('media.setAsCover') }}</el-button>
          <el-button size="small" type="danger" @click="remove(item)">{{ t('actions.remove') }}</el-button>
        </div>
      </article>
    </div>
    <EmptyState v-else-if="!pending.length" :title="t('media.noMedia')" :description="t('media.noMediaDescription')" />
  </section>
</template>
