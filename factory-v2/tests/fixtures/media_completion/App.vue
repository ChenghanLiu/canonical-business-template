<script setup lang="ts">
import { ref } from 'vue'
import ProductHero from './components/ui/ProductHero.vue'
import EntityImage from './components/ui/EntityImage.vue'
import layout from './config/fixture-layout.json'
const page = ref('home'), selected = ref<string | number | null>(null)
const entries = Object.freeze([
  { id: 0, name: 'Collection zero', description: 'Shared reference materials.', category: 'Reference', status: 'Available', rate: 'Open collection', availability: 'Published' },
  { id: 7, name: 'Collection seven', description: 'Working notes and observations.', category: 'Reference', status: 'Draft', rate: 'Working collection', availability: 'Draft' },
  { id: 'gamma', name: 'Collection gamma', description: 'Archive and supporting materials.', category: 'Archive', status: 'Published', rate: 'Archive', availability: 'Published' },
  { id: 99, name: 'Collection without image', description: 'Text reference.', category: 'Reference', status: 'Available', rate: 'Open collection', availability: 'Published' }
])
const original = JSON.stringify(entries)
</script>
<template>
  <main class="canvas">
    <ProductHero v-if="page === 'home'" title="Atlas Collections" eyebrow="Shared workspace"
      description="Collections, observations and reference materials." primary-label="Browse collections"
      media-slot="overview" image-alt="Representative fieldwork photograph" @primary="page = 'browse'" />
    <div v-else data-testid="browse">
      <el-button data-testid="home" @click="page = 'home'">Home</el-button>
      <h1>Collections</h1>
    </div>
    <h2 v-if="page === 'home'">Collection highlights</h2>
    <div class="entity-grid" :class="layout.layout">
      <article v-for="entry in entries" :key="entry.id" :data-entity-id="entry.id">
        <EntityImage entity-type="collection" :entity-id="entry.id" />
        <h3>{{ entry.name }}</h3>
        <p class="entity-meta">{{ entry.category }} · {{ entry.status }}</p>
        <el-button data-testid="inspect-entry" @click="selected = entry.id">Inspect</el-button>
      </article>
    </div>
    <output id="selection">{{ selected }}</output>
    <output id="business-unchanged">{{ JSON.stringify(entries) === original }}</output>
  </main>
</template>
<style scoped>
.entity-grid { display: grid; gap: 16px; }
.entity-grid.grid { grid-template-columns: repeat(3, minmax(0, 1fr)); }
.entity-grid.list { grid-template-columns: 1fr; }
.entity-grid :deep(.entity-image) { aspect-ratio: 16 / 9; }
</style>
