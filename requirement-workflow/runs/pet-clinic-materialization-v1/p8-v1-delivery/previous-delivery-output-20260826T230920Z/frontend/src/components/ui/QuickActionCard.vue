<script setup lang="ts">
defineProps<{ title: string; description?: string; action?: string }>()
</script>
<template>
  <button class="quick-action">
    <strong>{{ title }}</strong>
    <span>{{ description }}</span>
    <em v-if="action">{{ action }}</em>
  </button>
</template>
