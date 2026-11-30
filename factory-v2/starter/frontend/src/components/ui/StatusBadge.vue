<script setup lang="ts">
withDefaults(defineProps<{ status: string; tone?: 'success' | 'warning' | 'danger' | 'info' }>(), { tone: 'info' })
</script>
<template><span class="status-badge" :class="`status-badge--${tone}`">{{ status }}</span></template>
