<script setup lang="ts">
import { computed, ref, watch } from 'vue'
import { Picture } from '@element-plus/icons-vue'
import { entityMedia, entityMediaKey, getEntityMedia, localImagePath, type EntityIdentity, type EntityMedia } from '../../presentation/entity-media'

const props = withDefaults(defineProps<{
  media?: EntityMedia
  alt?: string
  fallbackLabel?: string
  representativeLabel?: string
  entityType?: string
  entityId?: EntityIdentity
}>(), { alt: 'Representative image', fallbackLabel: 'No image available', representativeLabel: 'Representative image' })
const selectedMedia = computed(() => props.media || (props.entityType ? getEntityMedia(entityMedia, props.entityType, props.entityId) : undefined))
const source = computed(() => localImagePath(selectedMedia.value?.localPath))
const failed = ref(false)
watch(source, () => { failed.value = false })
</script>

<template>
  <figure class="entity-image" :data-media-state="source && !failed ? 'image' : 'fallback'" :data-media-entity="entityType && entityId != null ? entityMediaKey(entityType, entityId) : undefined">
    <img v-if="source && !failed" :src="source" :alt="alt" loading="lazy" @error="failed = true" />
    <div v-else class="entity-image__fallback" role="img" :aria-label="fallbackLabel">
      <el-icon aria-hidden="true"><slot name="fallback-icon"><Picture /></slot></el-icon>
    </div>
    <figcaption v-if="source && !failed && selectedMedia && (selectedMedia.purpose === 'representative' || !media)">
      <a v-if="!media && selectedMedia.provenance.startsWith('/assets/')" :href="selectedMedia.provenance" target="_blank" rel="noopener noreferrer">{{ selectedMedia.purpose === 'representative' ? representativeLabel : 'Image source and license' }}</a>
      <template v-else>{{ representativeLabel }}</template>
    </figcaption>
  </figure>
</template>

<style scoped>
.entity-image { position: relative; width: 100%; aspect-ratio: 4 / 3; margin: 0; overflow: hidden; border-radius: 6px; background: var(--color-subtle); color: var(--color-text-secondary); }
.entity-image img { position: absolute; inset: 0; display: block; width: 100%; height: 100%; object-fit: cover; object-position: center; }
.entity-image__fallback { position: absolute; inset: 0; display: grid; place-items: center; }
.entity-image__fallback .el-icon { font-size: 32px; }
.entity-image figcaption { position: absolute; left: 8px; bottom: 8px; max-width: calc(100% - 16px); padding: 4px 6px; border-radius: 4px; font-size: 11px; line-height: 1.4; background: var(--color-surface); color: var(--color-text); overflow-wrap: anywhere; }
.entity-image figcaption a { color: inherit; }
@media (max-width: 640px) {
  .entity-image img { object-position: 50% 45%; }
}
</style>
