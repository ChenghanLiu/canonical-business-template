<script setup lang="ts">
import { t } from '../../locales'
defineProps<{ title?: string; description?: string }>()
</script>
<template>
  <div class="state-box state-box--empty"><strong>{{ title || t('states.emptyTitle') }}</strong><span>{{ description || t('states.emptyDescription') }}</span></div>
</template>
