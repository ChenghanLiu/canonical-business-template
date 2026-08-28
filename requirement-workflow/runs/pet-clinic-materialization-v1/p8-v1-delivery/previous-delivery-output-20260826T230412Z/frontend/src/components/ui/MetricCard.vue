<script setup lang="ts">
defineProps<{ label: string; value: string | number; trend?: string }>()
</script>
<template>
  <div class="metric-card-v2"><span>{{ label }}</span><strong>{{ value }}</strong><em>{{ trend }}</em></div>
</template>
