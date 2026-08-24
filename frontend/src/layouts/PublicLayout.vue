<script setup lang="ts">
import AppHeader from '../components/ui/AppHeader.vue'
</script>
<template>
  <div class="app-shell">
    <AppHeader mode="public" />
    <main class="canvas canvas--public"><router-view /></main>
  </div>
</template>
