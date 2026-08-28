<script setup lang="ts">
import { ref } from 'vue'
import { UploadFilled } from '@element-plus/icons-vue'
import { http } from '../../api/http'
import { t } from '../../locales'
const emit = defineEmits<{ uploaded: [asset: any] }>()
const uploading = ref(false)
async function upload(options: any) {
  uploading.value = true
  try {
    const form = new FormData()
    form.append('file', options.file)
    form.append('slotName', 'showcase')
    const res = await http.post<any, { data: any }>('/api/media', form)
    emit('uploaded', res.data)
    options.onSuccess(res.data)
  } catch (e) {
    options.onError(e)
  } finally {
    uploading.value = false
  }
}
</script>
<template>
  <el-upload class="image-uploader" drag :http-request="upload" accept="image/*,application/pdf" :show-file-list="false">
    <el-icon><UploadFilled /></el-icon>
    <strong>{{ uploading ? t('states.loading') : t('media.dropHere') }}</strong>
    <span>{{ t('media.boundToRecord') }}</span>
  </el-upload>
</template>
