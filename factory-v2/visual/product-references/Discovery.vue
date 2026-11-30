<script setup lang="ts">
import { computed, ref } from 'vue'
import { ArrowRight, Search, Location } from '@element-plus/icons-vue'
import ContextHero from '@golden/ContextHero.vue'
import EntityImage from '@golden/EntityImage.vue'
import { entityMediaKey, getEntityMedia, type EntityMediaMap } from '@presentation/entity-media'
const category = ref('All resources'), search = ref(''), selected = ref('urban-access')
const items = [{id:'urban-access',title:'Urban access study',category:'Places',detail:'North district \u00b7 Updated today',note:'Street-level observations and shared access notes.'},{id:'town-center',title:'Town center survey',category:'Places',detail:'Central district \u00b7 Updated yesterday',note:'Public spaces, entry points and site observations.'},{id:'interview-guide',title:'Field interview guide',category:'Documents',detail:'Shared library \u00b7 Updated 28 September',note:'A concise guide for your next field visit.'}]
// Intentional reuse of attributed teaching media, not photographs of these fixture places.
const mediaMap: EntityMediaMap = Object.fromEntries(['urban-access', 'town-center'].map(id =>
  [entityMediaKey('resource', id), {localPath:'/reference-assets/fieldwork.jpg',purpose:'representative',provenance:'assets/provenance.json'}]))
const filtered = computed(() => items.filter(item => (category.value === 'All resources' || item.category === category.value) && item.title.toLowerCase().includes(search.value.toLowerCase())))
const active = computed(() => items.find(item => item.id === selected.value)!)
function openWork() { window.location.href = '?page=workflow' }
</script>
<template>
  <main class="reference-content">
    <ContextHero title="Explore resources" description="Find the places and materials for your next task." :icon="Location" />
    <div class="discovery-layout">
      <aside class="category-list"><h2>Collections</h2><el-radio-group v-model="category"><el-radio v-for="name in ['All resources','Places','Documents']" :key="name" :value="name">{{ name }}</el-radio></el-radio-group></aside>
      <section class="discovery-results"><el-input v-model="search" :prefix-icon="Search" placeholder="Search resources" aria-label="Search resources" /><span class="meta">{{ filtered.length }} resources</span>
        <article v-for="item in filtered" :key="item.id" :data-entity-id="item.id" data-testid="resource-card" class="discovery-record" :class="{selected:selected === item.id}">
          <EntityImage :media="getEntityMedia(mediaMap, 'resource', item.id)" alt="Representative street access setting" />
          <div class="record-copy"><span class="kicker">{{ item.category }}</span><h2>{{ item.title }}</h2><p>{{ item.note }}</p><div class="record-bottom"><span>{{ item.detail }}</span><el-button data-testid="inspect-resource" :icon="ArrowRight" @click="selected = item.id">Inspect</el-button></div></div>
        </article>
        <p class="reference-credit">Representative fieldwork setting, not these places. Photo: Julian Herzog, CC BY 4.0. <a href="https://commons.wikimedia.org/wiki/File:Car2Go_Charging_Station_Stuttgart_2013_01.jpg">Source</a></p>
      </section>
      <aside class="discovery-preview"><span class="kicker">Selected resource</span><h2>{{ active.title }}</h2><p>{{ active.note }}</p><dl><div><dt>Collection</dt><dd>{{ active.category }}</dd></div><div><dt>Last update</dt><dd>1 October, 09:20</dd></div></dl><el-button type="primary" :icon="ArrowRight" @click="openWork">Open resource</el-button></aside>
    </div>
  </main>
</template>
