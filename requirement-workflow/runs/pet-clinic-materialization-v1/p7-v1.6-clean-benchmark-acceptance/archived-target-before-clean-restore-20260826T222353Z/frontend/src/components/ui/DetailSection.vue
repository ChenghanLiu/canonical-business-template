<script setup lang="ts">
defineProps<{ title: string }>()
</script>
<template>
  <section class="detail-section"><h3>{{ title }}</h3><slot /></section>
</template>
