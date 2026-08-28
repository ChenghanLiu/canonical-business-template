<script setup lang="ts">
import AppHeader from '../components/ui/AppHeader.vue'
</script>
<template>
  <div class="admin-shell-v2">
    <AppHeader mode="admin" />
    <main class="canvas canvas--admin"><router-view /></main>
  </div>
</template>
