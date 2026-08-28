<script setup lang="ts">
import { computed, onMounted, reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { http } from '../../api/http'
import PageHeader from '../../components/ui/PageHeader.vue'
import FilterBar from '../../components/ui/FilterBar.vue'
import EntityCard from '../../components/ui/EntityCard.vue'
import EmptyState from '../../components/ui/EmptyState.vue'
import LoadingState from '../../components/ui/LoadingState.vue'
import ErrorState from '../../components/ui/ErrorState.vue'
import PaginationBar from '../../components/ui/PaginationBar.vue'
import MediaPlaceholder from '../../components/ui/MediaPlaceholder.vue'
import { pageContent, pageTotal, apiMessage } from '../../utils/presentation'
import { firstImage, listPublicMedia, type MediaAsset } from '../../utils/media'
import { t } from '../../locales'
import { term } from '../../config/terminology'
import { activeUiDna, mediaEnabled } from '../../config/uiDna'
const router = useRouter()
const dna = activeUiDna
const rows = ref<any[]>([])
const loading = ref(false)
const error = ref('')
const page = ref(1)
const total = ref(0)
const media = ref<Record<number, MediaAsset[]>>({})
const query = reactive({ q: '', category: '' })
const pageSize = computed(() => dna.catalog.archetype === 'DENSE_LIST' ? 12 : dna.catalog.archetype === 'SPLIT_LIST_DETAIL' ? 8 : 9)
const categories = computed(() => Array.from(new Set(rows.value.map((row) => row.category).filter(Boolean))))
const preview = computed(() => rows.value[0])
async function load() {
  loading.value = true
  error.value = ''
  try {
    const res = await http.get<any, any>('/api/public/resources', { params: { ...query, page: page.value - 1, size: pageSize.value } })
    rows.value = pageContent(res.data)
    total.value = pageTotal(res.data)
    const pairs = mediaEnabled(dna.media.catalog) ? await Promise.all(rows.value.map(async (row) => {
      const [cover, gallery] = await Promise.all([
        listPublicMedia('RESOURCE', row.id, 'COVER').catch(() => []),
        ['high', 'very-high'].includes(dna.media.catalog) ? listPublicMedia('RESOURCE', row.id, 'GALLERY').catch(() => []) : Promise.resolve([])
      ])
      return [row.id, [...cover, ...gallery]] as const
    })) : []
    media.value = Object.fromEntries(pairs)
  } catch (e) {
    error.value = apiMessage(e)
  } finally {
    loading.value = false
  }
}
function reset() { query.q = ''; query.category = ''; load() }
function resourceImage(resource: any) { return firstImage(media.value[resource.id] || []) }
onMounted(load)
</script>
<template>
  <section class="ui-dna-listing">
    <PageHeader :title="term('catalog', 'plural')" :description="t('home.catalogListDescription')" />
    <FilterBar :search="query.q" :category="query.category" @update:search="query.q = $event" @update:category="query.category = $event" @apply="load" @reset="reset" />
    <LoadingState v-if="loading" />
    <ErrorState v-else-if="error" :message="error" />
    <div v-else-if="rows.length" class="listing-shell" :class="`listing-shell--${dna.catalog.archetype}`">
      <aside v-if="dna.catalog.archetype === 'CATEGORY_EXPLORER'" class="category-rail">
        <strong>{{ term('category', 'plural') }}</strong>
        <button v-for="category in categories" :key="category" @click="query.category = category; load()">{{ category }}</button>
      </aside>
      <div class="entity-grid">
        <EntityCard v-for="r in rows" :key="r.id" :entity="{ ...r, rate: t('home.configuredRate'), availability: `${r.availableQuantity} / ${r.totalQuantity}` }" :variant="dna.catalog.archetype" @action="router.push(`/resources/${r.id}`)">
          <template #media>
            <img v-if="resourceImage(r) && mediaEnabled(dna.media.catalog)" class="hero-image" :src="resourceImage(r)?.publicUrl" :alt="resourceImage(r)?.altText || r.name" />
            <MediaPlaceholder v-else-if="mediaEnabled(dna.media.catalog)" type="card" :label="t('media.mediaSlot')" />
          </template>
        </EntityCard>
      </div>
      <aside v-if="dna.catalog.archetype === 'SPLIT_LIST_DETAIL' && preview" class="split-preview">
        <h2>{{ preview.name }}</h2>
        <p>{{ preview.description || preview.summary }}</p>
        <div class="entity-meta"><span>{{ preview.category }}</span><span>{{ preview.availableQuantity }} / {{ preview.totalQuantity }}</span></div>
        <el-button type="primary" @click="router.push(`/resources/${preview.id}`)">{{ t('actions.details') }}</el-button>
      </aside>
    </div>
    <EmptyState v-else :title="t('states.noData')" :description="t('states.emptyDescription')" />
    <PaginationBar v-if="total > pageSize" :page="page" :total="total" :size="pageSize" @change="page = $event; load()" />
  </section>
</template>
