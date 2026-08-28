<script setup lang="ts">
import { t } from '../../locales'
defineProps<{ variant?: string; title: string; description: string; cta?: string }>()
defineEmits<{ cta: [] }>()
</script>
<template>
  <section class="hero-section" :class="`hero-section--${variant || 'visual'}`">
    <div class="hero-copy">
      <span class="eyebrow">{{ t('app.eyebrow') }}</span>
      <h1>{{ title }}</h1>
      <p>{{ description }}</p>
      <el-button v-if="cta" type="primary" size="large" @click="$emit('cta')">{{ cta }}</el-button>
    </div>
    <div class="hero-media"><slot name="media"><div class="placeholder placeholder--hero" /></slot></div>
  </section>
</template>
