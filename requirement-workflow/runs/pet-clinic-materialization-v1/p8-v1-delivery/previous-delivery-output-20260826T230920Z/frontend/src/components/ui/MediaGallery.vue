<script setup lang="ts">
import MediaPlaceholder from './MediaPlaceholder.vue'
import { t } from '../../locales'
defineProps<{ items: any[] }>()
defineEmits<{ remove: [item: any]; cover: [item: any] }>()
</script>
<template>
  <div class="media-gallery">
    <article v-for="item in items" :key="item.id || item.publicUrl" class="media-tile">
      <img v-if="item.publicUrl && item.mimeType?.startsWith('image/')" :src="item.publicUrl" :alt="item.altText || item.originalName" />
      <MediaPlaceholder v-else type="gallery" :label="item.originalName || t('media.galleryItem')" />
      <div><strong>{{ item.caption || item.originalName || t('media.uploadedMedia') }}</strong><span>{{ item.altText || t('media.altTextNotSet') }}</span></div>
      <div class="tile-actions"><el-button size="small" @click="$emit('cover', item)">{{ t('media.setAsCover') }}</el-button><el-button size="small" type="danger" @click="$emit('remove', item)">{{ t('actions.delete') }}</el-button></div>
    </article>
  </div>
</template>
