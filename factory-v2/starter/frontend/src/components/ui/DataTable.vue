<script setup lang="ts">
defineProps<{ rows: any[]; columns: { label: string; prop: string }[]; loading?: boolean }>()
function value(row: any, path: string) { return path.split('.').reduce((obj, key) => obj?.[key], row) }
</script>
<template>
  <el-table class="data-table-v2" :data="rows" v-loading="loading" border>
    <el-table-column v-for="col in columns" :key="col.prop" :label="col.label">
      <template #default="{ row }">{{ value(row, col.prop) }}</template>
    </el-table-column>
  </el-table>
</template>
