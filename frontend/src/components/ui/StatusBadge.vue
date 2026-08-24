<script setup lang="ts">
import { statusDisplay, statusTone } from '../../utils/presentation'
defineProps<{ status: string; tone?: 'success' | 'warning' | 'danger' | 'info' | 'neutral' }>()
</script>
<template>
  <span class="status-badge" :class="`status-badge--${tone || statusTone(status)}`">{{ statusDisplay(status) }}</span>
</template>
