<script setup lang="ts">
defineProps<{ eyebrow?: string; title: string; description?: string; actionLabel?: string }>()
defineEmits<{ action: [] }>()
</script>
<template>
  <div class="page-header">
    <div>
      <span v-if="eyebrow" class="eyebrow">{{ eyebrow }}</span>
      <h1>{{ title }}</h1>
      <p v-if="description">{{ description }}</p>
    </div>
    <el-button v-if="actionLabel" type="primary" @click="$emit('action')">{{ actionLabel }}</el-button>
  </div>
</template>
