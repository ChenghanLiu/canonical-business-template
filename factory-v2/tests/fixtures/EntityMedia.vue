<script setup lang="ts">
import { computed, ref } from 'vue'
import EntityImage from '@golden/EntityImage.vue'
import { entityMediaKey, getEntityMedia, localImagePath, type EntityMediaMap } from '@presentation/entity-media'

const entities = Object.freeze([Object.freeze({id:7,name:'Resource seven',status:'OPEN'}),
  Object.freeze({id:0,name:'Resource zero',status:'CLOSED'}),
  Object.freeze({id:99,name:'Unmapped resource',status:'OPEN'}),
  Object.freeze({id:8,name:'Unavailable photo',status:'OPEN'})])
const original = JSON.stringify(entities)
const selected = ref<number | null>(null)
const renamed = ref(false)
const brokenPath = ref('/reference-assets/missing.jpg')
const photo = {localPath:'/reference-assets/fieldwork.jpg',purpose:'representative' as const,provenance:'assets/provenance.json'}
const mediaMap = computed<EntityMediaMap>(() => ({
  [entityMediaKey('resource', 7)]: photo,
  [entityMediaKey('resource', 0)]: photo,
  [entityMediaKey('resource', 8)]: {...photo,localPath:brokenPath.value}
}))
const invalid = ['https://external.test/image.jpg','//external.test/image.jpg','data:image/png;base64,AA==',
  '/%2fexternal.test/image.jpg','/assets/../image.jpg','/assets/%2e%2e/image.jpg',
  '/assets\\image.jpg','/assets/%5c/image.jpg','/assets/image.jpg?redirect=1',
  '/assets/image.jpg#fragment','/assets/%00/image.jpg','/assets/%zz.jpg','/assets/image.svg','./image.jpg']
const checks = {
  stableIdentity: getEntityMedia(mediaMap.value, 'resource', '7')?.localPath === photo.localPath,
  zeroIdentity: !!getEntityMedia(mediaMap.value, 'resource', 0),
  namespaceIsolation: !getEntityMedia(mediaMap.value, 'other', 7),
  delimiterIsolation: entityMediaKey('a:b', 'c') !== entityMediaKey('a', 'b:c'),
  missingFallback: !getEntityMedia(mediaMap.value, 'resource', 99),
  invalidIdentity: [undefined, null, '', NaN].every(id => !getEntityMedia(mediaMap.value, 'resource', id)),
  localOnly: invalid.every(value => !localImagePath(value)),
  rejectsHotlinkMapping: !getEntityMedia({[entityMediaKey('resource', 7)]: {...photo, localPath:invalid[0]}}, 'resource', 7),
  unicodeLocal: localImagePath('/assets/示例.jpg') === '/assets/示例.jpg',
  metadataOnly: JSON.stringify(Object.keys(getEntityMedia(mediaMap.value, 'resource', 7)!).sort()) ===
    JSON.stringify(['localPath','provenance','purpose']),
  businessImageFieldAbsent: entities.every(entity => !('image' in entity) && !('imagePath' in entity))
}
</script>

<template>
  <main class="media-fixture">
    <h1>Entity media fixture</h1>
    <output id="mapping-checks">{{ JSON.stringify(checks) }}</output>
    <output id="business-unchanged">{{ JSON.stringify(entities) === original }}</output>
    <output id="selection">{{ selected }}</output>
    <el-button @click="renamed = !renamed">Rename display</el-button>
    <el-button @click="brokenPath = photo.localPath">Restore image</el-button>
    <section class="entity-list">
      <article v-for="entity in entities" :key="entity.id" :data-entity-id="entity.id" data-testid="entity-card">
        <EntityImage :media="getEntityMedia(mediaMap, 'resource', entity.id)" alt="Representative fieldwork setting" />
        <h2>{{ renamed && entity.id === 7 ? 'Renamed display' : entity.name }}</h2>
        <p>{{ entity.status }}</p>
        <el-button data-testid="inspect-entity" @click="selected = entity.id">Inspect</el-button>
      </article>
    </section>
    <EntityImage data-testid="remote-image" :media="{...photo,localPath:invalid[0]}" />
  </main>
</template>

<style scoped>
.media-fixture { padding: 20px; color: var(--color-text); }
.media-fixture output { display: block; overflow-wrap: anywhere; }
.entity-list { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 16px; margin-block: 20px; }
.entity-list article { min-width: 0; }
.entity-list h2 { font-size: 18px; overflow-wrap: anywhere; }
.media-fixture > .entity-image { width: 160px; }
@media (max-width: 640px) { .entity-list { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
</style>
