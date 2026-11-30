<script setup lang="ts">
import type { Component } from 'vue'
defineProps<{ title: string; eyebrow?: string; description?: string; context?: string; icon?: Component }>()
</script>

<template>
  <section class="context-hero">
    <div class="context-hero__identity">
      <el-icon v-if="icon" class="context-hero__icon" aria-hidden="true"><component :is="icon" /></el-icon>
      <div class="context-hero__copy">
        <span v-if="eyebrow" class="eyebrow">{{ eyebrow }}</span>
        <h1>{{ title }}</h1><p v-if="description">{{ description }}</p>
        <div v-if="context || $slots.context" class="context-hero__context"><slot name="context">{{ context }}</slot></div>
      </div>
    </div>
    <div v-if="$slots.actions" class="context-hero__actions"><slot name="actions" /></div>
  </section>
</template>

<style scoped>
.context-hero { display: flex; justify-content: space-between; align-items: center; gap: 24px; padding: 24px 0; border-bottom: 1px solid var(--color-border); color: var(--color-text); min-width: 0; }
.context-hero__identity { display: flex; align-items: start; gap: 16px; min-width: 0; flex: 1; }
.context-hero__icon { flex: 0 0 44px; width: 44px; height: 44px; font-size: 24px; border-radius: 8px; color: var(--color-primary); background: var(--color-subtle); }
.context-hero__copy { min-width: 0; }
.context-hero h1 { font-size: 24px; line-height: 1.35; font-weight: 650; margin: 4px 0 8px; letter-spacing: 0; overflow-wrap: anywhere; }
.context-hero p { margin: 0; font-size: 14px; line-height: 1.65; color: var(--color-text-secondary); }
.context-hero__context { margin-top: 12px; font-size: 13px; color: var(--color-text-secondary); }
.context-hero__actions { display: flex; flex-wrap: wrap; gap: 8px; max-width: 100%; }
.context-hero :deep(.el-button) { margin: 0; max-width: 100%; height: auto; min-height: 36px; }
.context-hero :deep(.el-button span) { white-space: normal; overflow-wrap: anywhere; }
@media (max-width: 640px) {
  .context-hero { flex-direction: column; align-items: stretch; gap: 16px; padding: 20px 0; }
  .context-hero__identity { gap: 12px; }
  .context-hero__actions { padding-inline-start: 56px; }
}
</style>
