<script setup lang="ts">
import { onMounted, reactive, ref } from 'vue'
import { ElMessage } from 'element-plus'
import { http } from '../../api/http'
import PageHeader from '../../components/ui/PageHeader.vue'
import StatusBadge from '../../components/ui/StatusBadge.vue'
import EmptyState from '../../components/ui/EmptyState.vue'
import ErrorState from '../../components/ui/ErrorState.vue'
import EntityMediaEditor from '../../components/ui/EntityMediaEditor.vue'
import { apiMessage, pageContent, shortDate } from '../../utils/presentation'
import { statusLabel, t } from '../../locales'

const rows = ref<any[]>([])
const selected = ref<any | null>(null)
const loading = ref(false)
const error = ref('')
const filters = reactive({ status: '', rating: undefined as number | undefined, targetType: '' })

async function load() {
  loading.value = true
  error.value = ''
  try {
    const res = await http.get<any, any>('/api/reviews/moderation', { params: { ...(filters.status ? { status: filters.status } : {}), size: 50 } })
    rows.value = pageContent(res.data).filter((review: any) => {
      if (filters.rating && review.rating !== filters.rating) return false
      if (filters.targetType && review.targetType !== filters.targetType) return false
      return true
    })
    if (selected.value) selected.value = rows.value.find((review) => review.id === selected.value.id) || null
  } catch (e) {
    error.value = apiMessage(e)
  } finally {
    loading.value = false
  }
}
async function moderate(review: any, status: 'VISIBLE' | 'HIDDEN') {
  try {
    await http.post(`/api/reviews/${review.id}/moderate`, { status })
    ElMessage.success(status === 'VISIBLE' ? t('reviews.visibleMessage') : t('reviews.hiddenMessage'))
    await load()
  } catch (e) { ElMessage.error(apiMessage(e)) }
}
function reset() {
  filters.status = ''
  filters.rating = undefined
  filters.targetType = ''
  load()
}
onMounted(load)
</script>

<template>
  <section>
    <PageHeader :title="t('reviews.moderationTitle')" :description="t('reviews.moderationDescription')" />
    <section class="toolbar-panel">
      <el-select v-model="filters.status" clearable :placeholder="t('reviews.visibility')">
        <el-option :label="statusLabel('PENDING')" value="PENDING" />
        <el-option :label="statusLabel('VISIBLE')" value="VISIBLE" />
        <el-option :label="statusLabel('HIDDEN')" value="HIDDEN" />
      </el-select>
      <el-select v-model="filters.rating" clearable :placeholder="t('admin.rating')">
        <el-option v-for="rating in [5,4,3,2,1]" :key="rating" :label="`${rating} ${t('reviews.stars')}`" :value="rating" />
      </el-select>
      <el-select v-model="filters.targetType" clearable :placeholder="t('reviews.target')">
        <el-option :label="t('reviews.catalogItem')" value="RESOURCE" />
        <el-option :label="t('admin.orders')" value="ORDER" />
      </el-select>
      <el-button @click="reset">{{ t('actions.reset') }}</el-button>
      <el-button type="primary" @click="load">{{ t('actions.apply') }}</el-button>
    </section>
    <ErrorState v-if="error" :message="error" />
    <div v-else class="admin-split">
      <section class="queue-list" :aria-busy="loading">
        <article v-for="review in rows" :key="review.id" class="thin-card review-row" @click="selected = review">
          <div class="row-between">
            <strong>{{ review.owner?.displayName || review.owner?.username }}</strong>
            <StatusBadge :status="review.status" />
          </div>
          <p class="card-meta">{{ review.targetType }} #{{ review.targetId }} · {{ shortDate(review.createdAt) }}</p>
          <el-rate :model-value="review.rating" disabled />
          <p>{{ review.text }}</p>
          <div class="row-actions">
            <el-button v-if="review.status !== 'VISIBLE'" size="small" type="primary" @click.stop="moderate(review, 'VISIBLE')">{{ statusLabel('VISIBLE') }}</el-button>
            <el-button v-if="review.status !== 'HIDDEN'" size="small" @click.stop="moderate(review, 'HIDDEN')">{{ statusLabel('HIDDEN') }}</el-button>
          </div>
        </article>
        <EmptyState v-if="!loading && !rows.length" :title="t('reviews.noReviewsMatch')" :description="t('reviews.noReviewsMatchDescription')" />
      </section>
      <aside class="detail-panel">
        <template v-if="selected">
          <div class="row-between">
            <h2>{{ t('reviews.reviewNumber') }} #{{ selected.id }}</h2>
            <StatusBadge :status="selected.status" />
          </div>
          <p><strong>{{ t('reviews.reviewer') }}:</strong> {{ selected.owner?.displayName || selected.owner?.username }}</p>
          <p><strong>{{ t('reviews.target') }}:</strong> {{ selected.targetType }} #{{ selected.targetId }}</p>
          <el-rate :model-value="selected.rating" disabled />
          <p>{{ selected.text }}</p>
          <EntityMediaEditor owner-type="REVIEW" :owner-id="selected.id" slot-name="ATTACHMENT" :title="t('reviews.reviewImages')" readonly multiple />
        </template>
        <EmptyState v-else :title="t('reviews.selectReview')" :description="t('reviews.selectReviewDescription')" />
      </aside>
    </div>
  </section>
</template>
