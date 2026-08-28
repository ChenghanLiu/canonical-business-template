<script setup lang="ts">
import MegaMenu, { type NavGroup } from './MegaMenu.vue'
defineProps<{ open: boolean; groups: NavGroup[] }>()
defineEmits<{ close: [] }>()
</script>
<template>
  <MegaMenu :open="open" :groups="groups" @close="$emit('close')" />
</template>
