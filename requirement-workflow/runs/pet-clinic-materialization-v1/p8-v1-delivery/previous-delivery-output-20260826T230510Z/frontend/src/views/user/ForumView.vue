<script setup lang="ts">
import { computed, onMounted, reactive, ref } from 'vue'
import { ElMessage } from 'element-plus'
import { http } from '../../api/http'
import { useAuthStore } from '../../stores/auth'
import PageHeader from '../../components/ui/PageHeader.vue'
import EmptyState from '../../components/ui/EmptyState.vue'
import LoadingState from '../../components/ui/LoadingState.vue'
import ErrorState from '../../components/ui/ErrorState.vue'
import { apiMessage, pageContent, shortDate } from '../../utils/presentation'
import EntityMediaEditor from '../../components/ui/EntityMediaEditor.vue'
import { listPublicMedia, type MediaAsset } from '../../utils/media'
import { t } from '../../locales'
import { canSurface } from '../../config/surfacePolicy'
const auth = useAuthStore()
const canPost = computed(() => canSurface(auth, 'forum.post'))
const posts = ref<any[]>([])
const comments = ref<Record<number, any[]>>({})
const media = ref<Record<number, MediaAsset[]>>({})
const postMediaEditor = ref<any>(null)
const loading = ref(true)
const error = ref('')
const form = reactive({ title: '', content: '', imageUrl: '' })
const commentForms = reactive<Record<number, string>>({})
async function load() {
  loading.value = true
  error.value = ''
  try {
    posts.value = pageContent((await http.get<any, any>('/api/forum/posts', { params: { sort: 'createdAt,desc' } })).data)
    await Promise.all(posts.value.map(async (post) => {
      comments.value[post.id] = (await http.get<any, any>(`/api/forum/posts/${post.id}/comments`)).data || []
      media.value[post.id] = await listPublicMedia('FORUM_POST', post.id, 'ATTACHMENT').catch(() => [])
    }))
  } catch (e) { error.value = apiMessage(e) }
  finally { loading.value = false }
}
async function submit() {
  if (!form.title || !form.content) return ElMessage.error(t('forum.titleRequired'))
  try {
    const res = await http.post<any, any>('/api/forum/posts', form)
    if (postMediaEditor.value?.uploadPending) await postMediaEditor.value.uploadPending(res.data.id)
    ElMessage.success(t('forum.postPublished'))
    form.title = ''
    form.content = ''
    await load()
  } catch (e) { ElMessage.error(apiMessage(e)) }
}
async function addComment(id: number) {
  if (!commentForms[id]) return ElMessage.error(t('forum.commentRequired'))
  try {
    await http.post(`/api/forum/posts/${id}/comments`, { content: commentForms[id] })
    commentForms[id] = ''
    await load()
  } catch (e) { ElMessage.error(apiMessage(e)) }
}
async function like(id: number) {
  try { await http.post(`/api/forum/posts/${id}/like`); await load() }
  catch (e) { ElMessage.error(apiMessage(e)) }
}
async function moderate(id: number) {
  try { await http.delete(`/api/forum/posts/${id}`); ElMessage.success(t('forum.postRemoved')); await load() }
  catch (e) { ElMessage.error(apiMessage(e)) }
}
onMounted(load)
</script>
<template>
  <section>
    <PageHeader :title="t('forum.title')" :description="t('forum.description')" />
    <LoadingState v-if="loading" />
    <ErrorState v-else-if="error" :message="error" />
    <template v-else>
      <div class="split" :class="{ 'split--single': !canPost }">
        <section v-if="canPost" class="form-card">
          <h2>{{ t('forum.newPost') }}</h2>
          <el-form label-position="top">
            <el-form-item :label="t('admin.title')"><el-input v-model="form.title" /></el-form-item>
            <el-form-item :label="t('admin.contentBody')"><el-input v-model="form.content" type="textarea" rows="5" /></el-form-item>
            <EntityMediaEditor ref="postMediaEditor" owner-type="FORUM_POST" slot-name="ATTACHMENT" :title="t('forum.postImages')" :description="t('forum.postImagesDescription')" multiple />
            <el-button type="primary" @click="submit">{{ t('forum.publish') }}</el-button>
          </el-form>
        </section>
        <div class="activity-list">
          <article v-for="p in posts" :key="p.id" class="thin-card">
            <div class="row-between"><strong>{{ p.title }}</strong><span>{{ shortDate(p.createdAt) }}</span></div>
            <p>{{ p.content }}</p>
            <div v-if="media[p.id]?.length" class="media-gallery">
              <article v-for="item in media[p.id]" :key="item.id" class="media-tile"><img :src="item.publicUrl" :alt="item.altText || item.originalName" /></article>
            </div>
            <p class="card-meta">{{ t('common.by') }} {{ p.author?.displayName || p.author?.username }}</p>
            <div class="tile-actions">
              <el-button v-if="canPost" @click="like(p.id)">{{ t('forum.like') }}</el-button>
              <el-button v-if="auth.can('FORUM_MODERATE')" type="danger" @click="moderate(p.id)">{{ t('forum.moderate') }}</el-button>
            </div>
            <div class="comment-list">
              <p v-for="c in comments[p.id] || []" :key="c.id"><strong>{{ c.author?.displayName || c.author?.username }}:</strong> {{ c.content }}</p>
            </div>
            <el-input v-if="canPost" v-model="commentForms[p.id]" :placeholder="t('forum.addComment')" @keyup.enter="addComment(p.id)" />
          </article>
          <EmptyState v-if="!posts.length" :title="t('forum.noPosts')" :description="t('forum.noPostsDescription')" />
        </div>
      </div>
    </template>
  </section>
</template>
