<script setup lang="ts">
import { t } from '../../locales'
defineProps<{ type?: 'hero' | 'banner' | 'card' | 'avatar' | 'gallery' | 'venue'; label?: string }>()
</script>
<template>
  <div class="placeholder" :class="`placeholder--${type || 'card'}`"><span>{{ label || t('media.mediaSlot') }}</span></div>
</template>
