<script setup lang="ts">
import SearchInput from './SearchInput.vue'
import { t } from '../../locales'
import { term } from '../../config/terminology'
defineProps<{ search: string; category?: string }>()
defineEmits<{ 'update:search': [value: string]; 'update:category': [value: string]; apply: []; reset: [] }>()
</script>
<template>
  <div class="filter-bar">
    <SearchInput :model-value="search" @update:model-value="$emit('update:search', $event)" @search="$emit('apply')" />
    <el-select :model-value="category" :placeholder="term('category')" clearable @update:model-value="$emit('update:category', String($event || ''))">
      <el-option :label="term('catalog')" value="Equipment" />
      <el-option :label="t('admin.media')" value="Venue" />
      <el-option :label="term('reservation')" value="Service" />
    </el-select>
    <el-button @click="$emit('reset')">{{ t('actions.reset') }}</el-button>
    <el-button type="primary" @click="$emit('apply')">{{ t('actions.apply') }}</el-button>
  </div>
</template>
