<script setup lang="ts">
import SearchInput from './SearchInput.vue'
defineProps<{ search: string }>()
defineEmits<{ 'update:search': [value: string]; apply: []; reset: [] }>()
</script>
<template><div class="filter-bar"><SearchInput :model-value="search" @update:model-value="$emit('update:search', $event)" @search="$emit('apply')" /><slot /><el-button @click="$emit('reset')">Reset</el-button><el-button type="primary" @click="$emit('apply')">Apply</el-button></div></template>
