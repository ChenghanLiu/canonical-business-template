<script setup lang="ts">
import { t } from '../../locales'
defineProps<{ modelValue: string; placeholder?: string }>()
defineEmits<{ 'update:modelValue': [value: string]; search: [] }>()
</script>
<template>
  <el-input :model-value="modelValue" :placeholder="placeholder || t('actions.search')" clearable @update:model-value="$emit('update:modelValue', String($event))" @keyup.enter="$emit('search')" />
</template>
