<script setup lang="ts">
import { ArrowRight } from '@element-plus/icons-vue'
defineProps<{
  title: string; eyebrow?: string; summary?: string; context?: string; dateTime?: string
  actionLabel?: string; stats?: { label: string; value: string | number; status?: string }[]
}>()
defineEmits<{ action: [] }>()
</script>

<template>
  <section class="operational-hero">
    <div class="operational-hero__heading">
      <div class="operational-hero__identity">
        <span v-if="eyebrow" class="eyebrow">{{ eyebrow }}</span>
        <h1>{{ title }}</h1><p v-if="summary">{{ summary }}</p>
      </div>
      <div class="operational-hero__context">
        <time v-if="context" :datetime="dateTime">{{ context }}</time>
        <slot name="actions"><el-button v-if="actionLabel" type="primary" :icon="ArrowRight" @click="$emit('action')">{{ actionLabel }}</el-button></slot>
      </div>
    </div>
    <dl v-if="stats?.length" class="operational-hero__stats">
      <div v-for="stat in stats" :key="stat.label"><dt>{{ stat.label }}</dt><dd>{{ stat.value }}</dd><span v-if="stat.status">{{ stat.status }}</span></div>
    </dl>
    <slot name="status" />
  </section>
</template>

<style scoped>
.operational-hero { background: var(--color-surface); color: var(--color-text); padding: 24px; border-block: 1px solid var(--color-border); border-inline-start: 3px solid var(--color-primary); min-width: 0; }
.operational-hero__heading { display: flex; justify-content: space-between; align-items: start; gap: 24px; }
.operational-hero__identity { min-width: 0; flex: 1; }
.operational-hero h1 { margin: 6px 0 8px; font-size: 24px; line-height: 1.35; font-weight: 650; letter-spacing: 0; overflow-wrap: anywhere; }
.operational-hero p { margin: 0; color: var(--color-text-secondary); line-height: 1.6; }
.operational-hero__context { display: flex; align-items: center; flex-wrap: wrap; justify-content: end; gap: 12px; max-width: 100%; }
.operational-hero time { font-size: 13px; color: var(--color-text-secondary); }
.operational-hero :deep(.el-button) { margin: 0; max-width: 100%; height: auto; min-height: 36px; }
.operational-hero :deep(.el-button span) { white-space: normal; overflow-wrap: anywhere; }
.operational-hero__stats { display: grid; grid-template-columns: repeat(auto-fit, minmax(min(140px, 100%), 1fr)); margin: 20px 0 0; padding-top: 18px; gap: 20px; border-top: 1px solid var(--color-border); }
.operational-hero__stats div { min-width: 0; }
.operational-hero dt, .operational-hero__stats span { font-size: 12px; color: var(--color-text-secondary); overflow-wrap: anywhere; }
.operational-hero dd { margin: 6px 0; font-size: 24px; font-weight: 650; overflow-wrap: anywhere; }
@media (max-width: 640px) {
  .operational-hero { padding: 20px; }
  .operational-hero__heading { flex-direction: column; gap: 16px; }
  .operational-hero__context { justify-content: start; }
}
</style>
