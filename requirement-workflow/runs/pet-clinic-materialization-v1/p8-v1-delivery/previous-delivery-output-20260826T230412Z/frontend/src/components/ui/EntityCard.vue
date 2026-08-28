<script setup lang="ts">
import StatusBadge from './StatusBadge.vue'
import { t } from '../../locales'
defineProps<{ entity: any; variant?: string; actionLabel?: string }>()
defineEmits<{ action: [entity: any] }>()
</script>
<template>
  <article class="entity-card" :class="`entity-card--${variant || 'compact_cards'}`">
    <div class="entity-card__media"><slot name="media"><div class="placeholder placeholder--card" /></slot></div>
    <div class="entity-card__body">
      <div class="row-between"><h3>{{ entity.name }}</h3><StatusBadge :status="entity.status || 'ACTIVE'" /></div>
      <p>{{ entity.description || entity.category }}</p>
      <div class="entity-meta"><span>{{ entity.category }}</span><span>{{ entity.rate }}</span><span>{{ entity.availability }}</span></div>
      <el-button @click="$emit('action', entity)">{{ actionLabel || t('actions.details') }}</el-button>
    </div>
  </article>
</template>
