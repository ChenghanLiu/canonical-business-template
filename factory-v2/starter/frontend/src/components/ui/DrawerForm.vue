<script setup lang="ts">
import { t } from '../../locales'
defineProps<{ modelValue: boolean; title: string }>()
defineEmits<{ 'update:modelValue': [value: boolean]; submit: [] }>()
</script>
<template>
  <el-drawer :model-value="modelValue" :title="title" size="min(520px, 92vw)" @update:model-value="$emit('update:modelValue', $event)">
    <slot />
    <template #footer><el-button native-type="button" @click="$emit('update:modelValue', false)">{{ t('actions.cancel') }}</el-button><el-button native-type="button" type="primary" @click="$emit('submit')">{{ t('actions.save') }}</el-button></template>
  </el-drawer>
</template>
