<script setup lang="ts">
import { computed, onMounted, reactive, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { http } from '../../api/http'
import { useAuthStore } from '../../stores/auth'
import PageHeader from '../../components/ui/PageHeader.vue'
import MediaPlaceholder from '../../components/ui/MediaPlaceholder.vue'
import StatusBadge from '../../components/ui/StatusBadge.vue'
import DetailSection from '../../components/ui/DetailSection.vue'
import FormSection from '../../components/ui/FormSection.vue'
import LoadingState from '../../components/ui/LoadingState.vue'
import ErrorState from '../../components/ui/ErrorState.vue'
import EmptyState from '../../components/ui/EmptyState.vue'
import { apiMessage, money, shortDate } from '../../utils/presentation'
import { firstImage, listPublicMedia, type MediaAsset } from '../../utils/media'
import { t } from '../../locales'
import { term } from '../../config/terminology'
import { activeUiDna, mediaEnabled } from '../../config/uiDna'
import { isModuleEnabled } from '../../config/moduleConfig'
import { canSurface } from '../../config/surfacePolicy'
const route = useRoute()
const router = useRouter()
const auth = useAuthStore()
const dna = activeUiDna
const resource = ref<any>(null)
const cover = ref<MediaAsset[]>([])
const gallery = ref<MediaAsset[]>([])
const reviews = ref<any[]>([])
const reviewMedia = ref<Record<number, MediaAsset[]>>({})
const loading = ref(true)
const error = ref('')
const submitting = ref(false)
const booking = reactive({ startTime: '', endTime: '', amount: 0, notes: '' })
const order = reactive({ quantity: 1, unitPrice: 10 })
const rental = reactive({ rentalStart: '', expectedEnd: '', rentalPrice: 10, deposit: 0 })
const showReservationForm = computed(() => !auth.isLoggedIn || canSurface(auth, 'reservation.create.self'))
const showOrderForm = computed(() => !auth.isLoggedIn || canSurface(auth, 'order.create.self'))
const showRentalForm = computed(() => !auth.isLoggedIn || canSurface(auth, 'rental.create.self'))
async function load() {
  loading.value = true
  try {
    resource.value = (await http.get<any, any>(`/api/public/resources/${route.params.id}`)).data
    const id = Number(route.params.id)
    cover.value = mediaEnabled(dna.media.detail) ? await listPublicMedia('RESOURCE', id, 'COVER').catch(() => []) : []
    gallery.value = ['high', 'very-high'].includes(dna.media.detail) ? await listPublicMedia('RESOURCE', id, 'GALLERY').catch(() => []) : []
    const reviewRes = isModuleEnabled('review') ? await http.get<any, any>('/api/reviews/public', { params: { targetType: 'RESOURCE', targetId: id, size: 6 } }).catch(() => null) : null
    reviews.value = reviewRes ? (reviewRes.data?.content || []) : []
    const mediaEntries = mediaEnabled(dna.media.detail) ? await Promise.all(reviews.value.map(async (review) => [review.id, await listPublicMedia('REVIEW', review.id, 'ATTACHMENT').catch(() => [])] as const)) : []
    reviewMedia.value = Object.fromEntries(mediaEntries)
  }
  catch (e) { error.value = apiMessage(e) }
  finally { loading.value = false }
}
async function submitBooking() {
  if (!auth.isLoggedIn) return router.push('/login')
  if (!canSurface(auth, 'reservation.create.self')) return router.push('/access-denied')
  if (!booking.startTime || !booking.endTime) return ElMessage.error(t('errors.badRequest'))
  submitting.value = true
  try {
    await http.post('/api/bookings', { ...booking, resourceId: resource.value.id })
    ElMessage.success(t('actions.create'))
    router.push('/account')
  } catch (e) { ElMessage.error(apiMessage(e)) }
  finally { submitting.value = false }
}
async function submitOrder() {
  if (!auth.isLoggedIn) return router.push('/login')
  if (!canSurface(auth, 'order.create.self')) return router.push('/access-denied')
  if (order.quantity < 1 || order.unitPrice <= 0) return ElMessage.error(t('errors.badRequest'))
  submitting.value = true
  try {
    await http.post('/api/orders', { items: [{ resourceId: resource.value.id, itemName: resource.value.name, ...order }] })
    ElMessage.success(t('actions.create'))
    router.push('/account')
  } catch (e) { ElMessage.error(apiMessage(e)) }
  finally { submitting.value = false }
}
async function submitRental() {
  if (!auth.isLoggedIn) return router.push('/login')
  if (!canSurface(auth, 'rental.create.self')) return router.push('/access-denied')
  if (!rental.rentalStart || !rental.expectedEnd) return ElMessage.error(t('errors.badRequest'))
  submitting.value = true
  try {
    await http.post('/api/rentals', { ...rental, resourceId: resource.value.id })
    ElMessage.success(t('actions.create'))
    router.push('/account')
  } catch (e) { ElMessage.error(apiMessage(e)) }
  finally { submitting.value = false }
}
onMounted(load)
function primaryImage() { return firstImage([...cover.value, ...gallery.value]) }
</script>
<template>
  <section class="detail-shell" :class="`detail-shell--${dna.detail.archetype}`">
    <LoadingState v-if="loading" />
    <ErrorState v-else-if="error" :message="error" />
    <template v-else-if="resource">
      <PageHeader :title="resource.name" :description="resource.description" />
      <div v-if="dna.detail.archetype === 'GALLERY_FIRST' && mediaEnabled(dna.media.detail)" class="thin-card">
        <img v-if="primaryImage()" class="detail-image" :src="primaryImage()?.publicUrl" :alt="primaryImage()?.altText || resource.name" />
        <MediaPlaceholder v-else type="venue" :label="t('media.mediaSlot')" />
      </div>
      <div class="detail-grid">
        <div v-if="dna.detail.archetype !== 'SERVICE_DETAIL' && dna.detail.archetype !== 'GALLERY_FIRST' && mediaEnabled(dna.media.detail)" class="thin-card">
          <img v-if="primaryImage()" class="detail-image" :src="primaryImage()?.publicUrl" :alt="primaryImage()?.altText || resource.name" />
          <MediaPlaceholder v-else type="venue" :label="t('media.mediaSlot')" />
        </div>
        <DetailSection :title="`${term('catalog')} ${t('admin.summary')}`">
          <p><strong>{{ term('category') }}:</strong> {{ resource.category }}</p>
          <p><strong>{{ t('admin.status') }}:</strong> <StatusBadge :status="resource.status" /></p>
          <p><strong>{{ t('admin.enabled') }}:</strong> {{ resource.availableQuantity }} / {{ resource.totalQuantity }}</p>
          <p><strong>{{ t('actions.update') }}:</strong> {{ shortDate(resource.updatedAt) }}</p>
        </DetailSection>
        <DetailSection v-if="dna.detail.archetype === 'SERVICE_DETAIL'" :title="t('uiDna.serviceProcess')">
          <p>{{ t('detail.reservationDescription') }}</p>
          <p>{{ t('detail.orderDescription') }}</p>
          <p>{{ t('detail.rentalDescription') }}</p>
        </DetailSection>
      </div>
      <div v-if="gallery.length && mediaEnabled(dna.media.detail)" class="media-gallery">
        <article v-for="item in gallery" :key="item.id" class="media-tile">
          <img :src="item.publicUrl" :alt="item.altText || item.originalName" />
          <div><strong>{{ item.caption || item.originalName }}</strong><span>{{ t('media.gallery') }}</span></div>
        </article>
      </div>
      <section v-if="isModuleEnabled('review')" class="chart-panel">
        <div class="row-between">
          <h2>{{ term('review', 'plural') }}</h2>
          <StatusBadge :status="`${reviews.length} ${t('common.visible')}`" tone="info" />
        </div>
        <div v-if="reviews.length" class="content-grid">
          <article v-for="review in reviews" :key="review.id" class="thin-card">
            <div class="row-between">
              <strong>{{ review.owner?.displayName || review.owner?.username || t('admin.user') }}</strong>
              <span class="card-meta">{{ shortDate(review.createdAt) }}</span>
            </div>
            <el-rate :model-value="review.rating" disabled />
            <p>{{ review.text }}</p>
            <div v-if="reviewMedia[review.id]?.length" class="media-gallery">
              <article v-for="item in reviewMedia[review.id]" :key="item.id" class="media-tile">
                <img :src="item.publicUrl" :alt="item.altText || item.originalName" />
                <div><strong>{{ item.caption || item.originalName }}</strong><span>{{ t('media.gallery') }}</span></div>
              </article>
            </div>
          </article>
        </div>
        <EmptyState v-else :title="t('states.noData')" :description="t('states.emptyDescription')" />
      </section>
      <div class="detail-grid">
        <FormSection v-if="showReservationForm" :title="`${t('actions.create')} ${term('reservation')}`" :description="t('detail.reservationDescription')">
          <el-form label-position="top">
            <el-form-item :label="t('admin.startTime')"><el-date-picker v-model="booking.startTime" type="datetime" value-format="YYYY-MM-DDTHH:mm:ss[Z]" /></el-form-item>
            <el-form-item :label="t('admin.endTime')"><el-date-picker v-model="booking.endTime" type="datetime" value-format="YYYY-MM-DDTHH:mm:ss[Z]" /></el-form-item>
            <el-form-item :label="t('admin.amount')"><el-input-number v-model="booking.amount" :min="0" /></el-form-item>
            <el-form-item :label="t('admin.note')"><el-input v-model="booking.notes" /></el-form-item>
            <el-button type="primary" :loading="submitting" @click="submitBooking">{{ t('actions.create') }}</el-button>
          </el-form>
        </FormSection>
        <FormSection v-if="showOrderForm" :title="`${t('actions.create')} ${term('order')}`" :description="t('detail.orderDescription')">
          <el-form label-position="top">
            <el-form-item :label="t('admin.quantity')"><el-input-number v-model="order.quantity" :min="1" /></el-form-item>
            <el-form-item :label="t('admin.unitPrice')"><el-input-number v-model="order.unitPrice" :min="0.01" :precision="2" /></el-form-item>
            <p>{{ t('admin.totalAmount') }}: {{ money(order.quantity * order.unitPrice) }}</p>
            <el-button type="primary" :loading="submitting" @click="submitOrder">{{ t('actions.create') }}</el-button>
          </el-form>
        </FormSection>
        <FormSection v-if="showRentalForm" :title="`${t('actions.create')} ${t('admin.rental')}`" :description="t('detail.rentalDescription')">
          <el-form label-position="top">
            <el-form-item :label="t('admin.rentalStart')"><el-date-picker v-model="rental.rentalStart" type="datetime" value-format="YYYY-MM-DDTHH:mm:ss[Z]" /></el-form-item>
            <el-form-item :label="t('admin.expectedEnd')"><el-date-picker v-model="rental.expectedEnd" type="datetime" value-format="YYYY-MM-DDTHH:mm:ss[Z]" /></el-form-item>
            <el-form-item :label="t('admin.rentalPrice')"><el-input-number v-model="rental.rentalPrice" :min="0" :precision="2" /></el-form-item>
            <el-form-item :label="t('admin.deposit')"><el-input-number v-model="rental.deposit" :min="0" :precision="2" /></el-form-item>
            <el-button type="primary" :loading="submitting" @click="submitRental">{{ t('actions.create') }}</el-button>
          </el-form>
        </FormSection>
      </div>
    </template>
  </section>
</template>
