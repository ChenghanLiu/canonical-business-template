<script setup lang="ts">
defineProps<{ items: { label: string; time: string; detail: string; state?: string }[] }>()
</script>
<template>
  <ol class="workflow-timeline">
    <li v-for="item in items" :key="item.label" :class="`timeline-${item.state || 'pending'}`">
      <span>{{ item.time }}</span><strong>{{ item.label }}</strong><p>{{ item.detail }}</p>
    </li>
  </ol>
</template>
