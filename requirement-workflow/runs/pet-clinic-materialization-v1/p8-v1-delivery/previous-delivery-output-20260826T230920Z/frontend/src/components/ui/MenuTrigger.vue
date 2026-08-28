<script setup lang="ts">
import { Close, Menu } from '@element-plus/icons-vue'
import { t } from '../../locales'
defineProps<{ open?: boolean }>()
defineEmits<{ toggle: [] }>()
</script>
<template>
  <button class="menu-trigger" :aria-expanded="open" :aria-label="t('navigation.openMenu')" @click="$emit('toggle')">
    <el-icon><component :is="open ? Close : Menu" /></el-icon>
    <span>{{ t('navigation.menu') }}</span>
  </button>
</template>
