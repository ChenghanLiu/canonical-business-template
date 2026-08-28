<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { http } from '../api/http'
import { appMeta } from '../appMeta'
import { activeUiDna, mediaEnabled, type HomepageSectionId } from '../config/uiDna'
import { isModuleEnabled } from '../config/moduleConfig'
import HeroSection from '../components/ui/HeroSection.vue'
import MediaPlaceholder from '../components/ui/MediaPlaceholder.vue'
import QuickActionCard from '../components/ui/QuickActionCard.vue'
import SectionHeader from '../components/ui/SectionHeader.vue'
import EntityCard from '../components/ui/EntityCard.vue'
import EmptyState from '../components/ui/EmptyState.vue'
import LoadingState from '../components/ui/LoadingState.vue'
import ErrorState from '../components/ui/ErrorState.vue'
import { pageContent, apiMessage } from '../utils/presentation'
import { firstImage, listPublicMedia, type MediaAsset } from '../utils/media'
import { t } from '../locales'
import { term } from '../config/terminology'
import { useAuthStore } from '../stores/auth'
import { defaultRouteFor, workspaceKind } from '../config/surfacePolicy'
const router = useRouter()
const auth = useAuthStore()
const banners = ref<any[]>([])
const announcements = ref<any[]>([])
const resources = ref<any[]>([])
const posts = ref<any[]>([])
const media = ref<Record<string, MediaAsset[]>>({})
const loading = ref(true)
const error = ref('')
const dna = activeUiDna
const sections = computed(() => dna.homepage.sections.filter((section) => {
  if (['ANNOUNCEMENT_STRIP', 'ANNOUNCEMENTS'].includes(section)) return isModuleEnabled('content')
  if (section === 'EDITORIAL_FEATURE') return isModuleEnabled('forum')
  return true
}))
const needsCatalog = computed(() => sections.value.some((section) => ['FEATURED_CATALOG', 'CATEGORY_EXPLORER', 'POPULAR_ITEMS', 'RECENT_ITEMS', 'CATALOG_DISCOVERY', 'SEARCH_DISCOVERY'].includes(section)))
const needsAnnouncements = computed(() => sections.value.some((section) => ['ANNOUNCEMENT_STRIP', 'ANNOUNCEMENTS'].includes(section)))
const needsForum = computed(() => sections.value.includes('EDITORIAL_FEATURE'))
const needsBanners = computed(() => mediaEnabled(dna.media.homepage) && ['high', 'very-high', 'medium'].includes(dna.media.homepage))
onMounted(async () => {
  try {
    const [bannerRes, announcementRes, resourceRes, postRes] = await Promise.all([
      needsBanners.value ? http.get<any, any>('/api/public/banners') : Promise.resolve({ data: [] }),
      needsAnnouncements.value ? http.get<any, any>('/api/public/announcements', { params: { size: 3, sort: 'createdAt,desc' } }) : Promise.resolve({ data: { content: [] } }),
      needsCatalog.value ? http.get<any, any>('/api/public/resources', { params: { size: 6 } }) : Promise.resolve({ data: { content: [] } }),
      needsForum.value ? http.get<any, any>('/api/forum/posts', { params: { size: 3, sort: 'createdAt,desc' } }) : Promise.resolve({ data: { content: [] } })
    ])
    banners.value = bannerRes.data || []
    announcements.value = pageContent(announcementRes.data)
    resources.value = pageContent(resourceRes.data)
    posts.value = pageContent(postRes.data)
    const mediaPairs = await Promise.all([
      ...banners.value.map(async (item) => [`BANNER:${item.id}`, await listPublicMedia('BANNER', item.id, 'IMAGE').catch(() => [])] as const),
      ...(mediaEnabled(dna.media.catalog) ? resources.value.map(async (item) => [`RESOURCE:${item.id}:COVER`, await listPublicMedia('RESOURCE', item.id, 'COVER').catch(() => [])] as const) : []),
      ...(dna.media.catalog === 'high' || dna.media.catalog === 'very-high' ? resources.value.map(async (item) => [`RESOURCE:${item.id}:GALLERY`, await listPublicMedia('RESOURCE', item.id, 'GALLERY').catch(() => [])] as const) : []),
      ...(mediaEnabled(dna.media.homepage) ? announcements.value.map(async (item) => [`ANNOUNCEMENT:${item.id}`, await listPublicMedia('ANNOUNCEMENT', item.id, 'COVER').catch(() => [])] as const) : [])
    ])
    media.value = Object.fromEntries(mediaPairs)
  } catch (e) {
    error.value = apiMessage(e)
  } finally {
    loading.value = false
  }
})
function resourceImage(resource: any) {
  return firstImage([...(media.value[`RESOURCE:${resource.id}:COVER`] || []), ...(media.value[`RESOURCE:${resource.id}:GALLERY`] || [])])
}
function bannerImage(banner: any) { return firstImage(media.value[`BANNER:${banner?.id}`] || []) }
function heroBanner() { return banners.value.find((banner) => bannerImage(banner)) }
function heroBannerImage() { const banner = heroBanner(); return banner ? bannerImage(banner) : undefined }
function announcementImage(item: any) { return firstImage(media.value[`ANNOUNCEMENT:${item.id}`] || []) }
function sectionClass(section: HomepageSectionId) {
  const classes: Partial<Record<HomepageSectionId, string>> = {
    ANNOUNCEMENT_STRIP: 'ui-dna-section--band',
    STATS_BAND: 'ui-dna-section--accent',
    CTA_BAND: 'ui-dna-section--accent',
    MEDIA_FEATURE: 'ui-dna-section--accent'
  }
  return classes[section] || ''
}
const categories = computed(() => Array.from(new Set(resources.value.map((item) => item.category).filter(Boolean))).slice(0, 6))
const featured = computed(() => resources.value.slice(0, dna.homepage.archetype === 'PREMIUM_VISUAL' ? 4 : 3))
const workspaceAction = computed(() => {
  if (!auth.isLoggedIn || !auth.user) {
    return { title: t('auth.login'), description: t('auth.sessionRequired'), action: t('auth.login'), path: '/login' }
  }
  const kind = workspaceKind(auth)
  const titles = {
    admin: t('navigation.adminDashboard'),
    operations: t('navigation.operations'),
    account: t('navigation.account'),
    worker: t('navigation.assignedWorkspace'),
    home: t('navigation.home')
  }
  return { title: titles[kind], description: t('home.workspaceDescription'), action: t('home.open'), path: defaultRouteFor(auth) }
})
</script>
<template>
  <section class="ui-dna-page ui-dna-home" :class="`ui-dna-home--${dna.homepage.archetype}`">
    <HeroSection :variant="dna.homepage.hero" :title="t('app.name', appMeta.name)" :description="t('app.subtitle', appMeta.subtitle)" :cta="t('home.browseCatalog')" @cta="router.push('/resources')">
      <template #media>
        <img v-if="heroBannerImage()" class="hero-image" :src="heroBannerImage()?.publicUrl" :alt="heroBannerImage()?.altText || heroBanner()?.title" />
        <MediaPlaceholder v-else type="hero" :label="t('home.heroMedia')" />
      </template>
    </HeroSection>
    <LoadingState v-if="loading" />
    <ErrorState v-else-if="error" :message="error" />
    <template v-else>
      <section v-for="section in sections" :key="section" class="ui-dna-section" :class="sectionClass(section)">
        <template v-if="section === 'QUICK_ACTIONS'">
          <div class="quick-grid">
            <QuickActionCard :title="t('home.exploreCatalog')" :description="t('home.exploreCatalogDescription')" :action="t('home.browse')" @click="router.push('/resources')" />
            <QuickActionCard :title="workspaceAction.title" :description="workspaceAction.description" :action="workspaceAction.action" @click="router.push(workspaceAction.path)" />
            <QuickActionCard v-if="isModuleEnabled('forum')" :title="t('home.community')" :description="t('home.communityDescription')" :action="t('home.visit')" @click="router.push('/forum')" />
          </div>
        </template>
        <template v-else-if="section === 'SEARCH_DISCOVERY'">
          <SectionHeader :title="t('uiDna.searchDiscovery')" :description="t('home.catalogListDescription')" />
          <div class="search-discovery"><el-input :placeholder="term('catalog', 'plural')" @keyup.enter="router.push('/resources')" /><el-button type="primary" @click="router.push('/resources')">{{ t('actions.search') }}</el-button></div>
        </template>
        <template v-else-if="section === 'FEATURED_CATALOG' || section === 'POPULAR_ITEMS' || section === 'RECENT_ITEMS' || section === 'CATALOG_DISCOVERY'">
          <SectionHeader :title="section === 'POPULAR_ITEMS' ? t('uiDna.popularItems') : t('home.featuredCatalog')" :description="t('home.featuredCatalogDescription')" />
          <div v-if="featured.length" class="entity-grid">
            <EntityCard v-for="r in featured" :key="r.id" :entity="{ ...r, rate: t('home.configuredRate'), availability: `${r.availableQuantity} / ${r.totalQuantity} ${t('home.available')}` }" :variant="dna.catalog.archetype" @action="router.push(`/resources/${r.id}`)">
              <template #media>
                <img v-if="resourceImage(r) && mediaEnabled(dna.media.catalog)" class="hero-image" :src="resourceImage(r)?.publicUrl" :alt="resourceImage(r)?.altText || r.name" />
                <MediaPlaceholder v-else-if="mediaEnabled(dna.media.catalog)" type="card" :label="t('home.catalogMedia')" />
              </template>
            </EntityCard>
          </div>
          <EmptyState v-else :title="t('home.noCatalogItems')" :description="t('home.noCatalogItemsDescription')" />
        </template>
        <template v-else-if="section === 'CATEGORY_EXPLORER'">
          <SectionHeader :title="t('uiDna.categoryExplorer')" :description="t('home.catalogListDescription')" />
          <div class="capability-grid">
            <article v-for="category in categories" :key="category" class="capability-tile"><strong>{{ category }}</strong><span class="card-meta">{{ term('catalog', 'plural') }}</span></article>
          </div>
        </template>
        <template v-else-if="section === 'CAPABILITY_GRID' || section === 'TRUST_SIGNALS' || section === 'HOW_IT_WORKS' || section === 'FEATURED_LOCATIONS'">
          <SectionHeader :title="section === 'HOW_IT_WORKS' ? t('uiDna.howItWorks') : t('uiDna.capabilities')" :description="t('uiDna.capabilitiesDescription')" />
          <div class="capability-grid">
            <article class="capability-tile"><strong>{{ term('reservation', 'plural') }}</strong><span class="card-meta">{{ t('detail.reservationDescription') }}</span></article>
            <article class="capability-tile"><strong>{{ term('order', 'plural') }}</strong><span class="card-meta">{{ t('detail.orderDescription') }}</span></article>
            <article class="capability-tile"><strong>{{ term('task', 'plural') }}</strong><span class="card-meta">{{ t('dashboard.nothingAssignedDescription') }}</span></article>
            <article class="capability-tile"><strong>{{ term('review', 'plural') }}</strong><span class="card-meta">{{ t('reviews.description') }}</span></article>
          </div>
        </template>
        <template v-else-if="section === 'ANNOUNCEMENT_STRIP' || section === 'ANNOUNCEMENTS'">
          <SectionHeader :title="t('home.announcements')" :description="t('home.announcementsDescription')" />
          <div class="content-grid">
            <article v-for="item in announcements" :key="item.id" class="thin-card">
              <img v-if="announcementImage(item)" class="content-cover" :src="announcementImage(item)?.publicUrl" :alt="announcementImage(item)?.altText || item.title" />
              <strong>{{ item.title }}</strong><p>{{ item.content }}</p>
            </article>
          </div>
        </template>
        <template v-else-if="section === 'EDITORIAL_FEATURE'">
          <SectionHeader :title="t('home.communityPreview')" :description="t('home.communityPreviewDescription')" />
          <div class="content-grid">
            <article v-for="post in posts" :key="post.id" class="thin-card"><strong>{{ post.title }}</strong><p>{{ post.content }}</p></article>
          </div>
        </template>
        <template v-else-if="section === 'MEDIA_FEATURE' || section === 'CTA_BAND' || section === 'STATS_BAND'">
          <SectionHeader :title="t('uiDna.productHighlights')" :description="t('uiDna.productHighlightsDescription')" />
          <div class="stats-band">
            <article class="stat-card"><span>{{ term('catalog', 'plural') }}</span><strong>{{ resources.length }}</strong></article>
            <article class="stat-card"><span>{{ t('home.announcements') }}</span><strong>{{ announcements.length }}</strong></article>
            <article class="stat-card"><span>{{ term('forum', 'plural') }}</span><strong>{{ posts.length }}</strong></article>
            <article class="stat-card"><span>{{ t('navigation.operations') }}</span><strong>{{ t('status.LIVE') }}</strong></article>
          </div>
        </template>
      </section>
    </template>
    <footer class="site-footer">{{ t('app.footer') }}</footer>
  </section>
</template>
