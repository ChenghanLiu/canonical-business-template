<script setup lang="ts">
import { onMounted } from 'vue'
import { activeUiProfile, applyUiProfile } from './config/uiProfile'
onMounted(() => applyUiProfile(activeUiProfile))
</script>
<template><router-view /></template>
