<script setup lang="ts">
import { computed, onMounted, reactive, ref } from 'vue'
import { ElMessage } from 'element-plus'
import { http } from '../../api/http'
import PageHeader from '../../components/ui/PageHeader.vue'
import StatusBadge from '../../components/ui/StatusBadge.vue'
import EmptyState from '../../components/ui/EmptyState.vue'
import EntityMediaEditor from '../../components/ui/EntityMediaEditor.vue'
import { apiMessage, pageContent, shortDate } from '../../utils/presentation'
import { t } from '../../locales'

type ReviewTarget = { targetType: string; targetId: number; label: string; detail: string }

const reviews = ref<any[]>([])
const targets = ref<ReviewTarget[]>([])
const editing = ref<any | null>(null)
const form = reactive({ targetKey: '', rating: 5, text: '' })
const selectedTarget = computed(() => targets.value.find((target) => `${target.targetType}:${target.targetId}` === form.targetKey))

async function load() {
  const [ownRes, targetRes] = await Promise.all([
    http.get<any, any>('/api/reviews/mine'),
    http.get<any, { data: ReviewTarget[] }>('/api/reviews/eligible-targets')
  ])
  reviews.value = pageContent(ownRes.data)
  targets.value = targetRes.data || []
  if (!form.targetKey && targets.value.length) form.targetKey = `${targets.value[0].targetType}:${targets.value[0].targetId}`
}
function resetForm() {
  editing.value = null
  form.rating = 5
  form.text = ''
  form.targetKey = targets.value[0] ? `${targets.value[0].targetType}:${targets.value[0].targetId}` : ''
}
function edit(review: any) {
  editing.value = review
  form.rating = review.rating
  form.text = review.text
  form.targetKey = `${review.targetType}:${review.targetId}`
}
async function submit() {
  try {
    const target = editing.value ? { targetType: editing.value.targetType, targetId: editing.value.targetId } : selectedTarget.value
    if (!target) return ElMessage.error(t('reviews.chooseCompletedItemError'))
    if (!form.text.trim()) return ElMessage.error(t('reviews.reviewRequired'))
    const payload = { targetType: target.targetType, targetId: target.targetId, rating: form.rating, text: form.text }
    if (editing.value) await http.put(`/api/reviews/${editing.value.id}`, payload)
    else await http.post('/api/reviews', payload)
    ElMessage.success(editing.value ? t('reviews.reviewUpdated') : t('reviews.reviewSubmitted'))
    resetForm()
    await load()
  } catch (e) { ElMessage.error(apiMessage(e)) }
}
async function remove(review: any) {
  try {
    await http.delete(`/api/reviews/${review.id}`)
    ElMessage.success(t('reviews.reviewDeleted'))
    await load()
  } catch (e) { ElMessage.error(apiMessage(e)) }
}
function targetLabel(review: any) {
  return targets.value.find((target) => target.targetType === review.targetType && target.targetId === review.targetId)?.label || `${review.targetType} #${review.targetId}`
}
onMounted(load)
</script>

<template>
  <section>
    <PageHeader :title="t('reviews.title')" :description="t('reviews.description')" />

    <section class="chart-panel">
      <div class="row-between">
        <h2>{{ editing ? t('reviews.editReview') : t('reviews.writeReview') }}</h2>
        <el-button v-if="editing" @click="resetForm">{{ t('reviews.cancelEdit') }}</el-button>
      </div>
      <el-form class="demo-form" label-position="top">
        <el-form-item :label="t('reviews.completedItem')">
          <el-select v-model="form.targetKey" :disabled="Boolean(editing)" :placeholder="t('reviews.chooseCompletedItem')">
            <el-option v-for="target in targets" :key="`${target.targetType}:${target.targetId}`" :label="`${target.label} - ${target.detail}`" :value="`${target.targetType}:${target.targetId}`" />
          </el-select>
        </el-form-item>
        <el-form-item :label="t('admin.rating')"><el-rate v-model="form.rating" /></el-form-item>
        <el-form-item :label="t('reviews.reviewNumber')"><el-input v-model="form.text" type="textarea" rows="4" maxlength="1200" show-word-limit /></el-form-item>
        <el-button type="primary" @click="submit">{{ editing ? t('reviews.saveReview') : t('reviews.submitReview') }}</el-button>
      </el-form>
      <EmptyState v-if="!targets.length" :title="t('reviews.noEligible')" :description="t('reviews.noEligibleDescription')" />
    </section>

    <section class="content-grid">
      <article v-for="review in reviews" :key="review.id" class="thin-card">
        <div class="row-between">
          <div>
            <strong>{{ targetLabel(review) }}</strong>
            <p class="card-meta">{{ shortDate(review.createdAt) }}</p>
          </div>
          <StatusBadge :status="review.status" />
        </div>
        <el-rate :model-value="review.rating" disabled />
        <p>{{ review.text }}</p>
        <EntityMediaEditor owner-type="REVIEW" :owner-id="review.id" slot-name="ATTACHMENT" :title="t('reviews.reviewImages')" :description="t('reviews.reviewImagesDescription')" multiple />
        <div v-if="review.status !== 'VISIBLE'" class="row-actions">
          <el-button size="small" @click="edit(review)">{{ t('actions.edit') }}</el-button>
          <el-button size="small" type="danger" @click="remove(review)">{{ t('actions.delete') }}</el-button>
        </div>
      </article>
    </section>
    <EmptyState v-if="!reviews.length" :title="t('reviews.noReviews')" :description="t('reviews.noReviewsDescription')" />
  </section>
</template>
