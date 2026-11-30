<script setup lang="ts">
defineProps<{ page: number; total: number; size?: number }>()
defineEmits<{ change: [page: number] }>()
</script>
<template>
  <div class="pagination-bar"><el-pagination background layout="prev, pager, next" :page-size="size || 10" :current-page="page" :total="total" @current-change="$emit('change', $event)" /></div>
</template>
