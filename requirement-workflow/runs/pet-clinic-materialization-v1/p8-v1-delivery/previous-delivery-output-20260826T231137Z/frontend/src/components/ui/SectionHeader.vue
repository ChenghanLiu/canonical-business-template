<script setup lang="ts">
defineProps<{ title: string; description?: string }>()
</script>
<template>
  <div class="section-header">
    <h2>{{ title }}</h2>
    <p v-if="description">{{ description }}</p>
  </div>
</template>
