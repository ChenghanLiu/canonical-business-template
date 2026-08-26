<script setup lang="ts">
import { t } from '../../locales'
defineProps<{ modelValue: boolean; title: string; message: string; danger?: boolean }>()
defineEmits<{ 'update:modelValue': [value: boolean]; confirm: [] }>()
</script>
<template>
  <el-dialog :model-value="modelValue" :title="title" width="420px" @update:model-value="$emit('update:modelValue', $event)">
    <p>{{ message }}</p>
    <template #footer><el-button native-type="button" @click="$emit('update:modelValue', false)">{{ t('actions.cancel') }}</el-button><el-button native-type="button" :type="danger ? 'danger' : 'primary'" @click="$emit('confirm')">{{ t('actions.confirm') }}</el-button></template>
  </el-dialog>
</template>
