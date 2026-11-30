<script setup lang="ts">
defineProps<{ title: string; description?: string }>()
</script>
<template>
  <section class="form-section"><h3>{{ title }}</h3><p v-if="description">{{ description }}</p><slot /></section>
</template>
