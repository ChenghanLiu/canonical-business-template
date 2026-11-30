<script setup lang="ts">
import { computed, ref } from 'vue'
import { Grid, User, ArrowRight } from '@element-plus/icons-vue'
import Entry from './Entry.vue'
import Landing from './Landing.vue'
import Discovery from './Discovery.vue'
import Workflow from './Workflow.vue'
import Operations from './Operations.vue'
import Management from './Management.vue'
import './fixture.css'
const pages = { entry: Entry, landing: Landing, discovery: Discovery, workflow: Workflow, operations: Operations, management: Management }
const selected = ref(new URLSearchParams(location.search).get('page') || 'landing')
const current = computed(() => pages[selected.value as keyof typeof pages] || Landing)
</script>
<template>
  <div class="reference-app">
    <header class="reference-header">
      <a class="reference-brand" href="?page=landing"><el-icon><Grid /></el-icon><strong>Atlas</strong><span>Fieldwork</span></a>
      <nav aria-label="Workspace"><a href="?page=landing">Overview</a><a href="?page=discovery">Explore</a><a href="?page=workflow">My work</a></nav>
      <el-button v-if="selected === 'entry'" text :icon="ArrowRight" @click="selected = 'discovery'">Explore</el-button>
      <el-tooltip v-else content="Account"><el-button aria-label="Account" :icon="User" circle /></el-tooltip>
    </header>
    <component :is="current" />
  </div>
</template>
