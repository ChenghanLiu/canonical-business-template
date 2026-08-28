<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { http } from '../../api/http'
import PageHeader from '../../components/ui/PageHeader.vue'
import StatusBadge from '../../components/ui/StatusBadge.vue'
import EmptyState from '../../components/ui/EmptyState.vue'
import { pageContent } from '../../utils/presentation'
import { t } from '../../locales'

const notifications = ref<any[]>([])
async function load() { const res = await http.get<any, any>('/api/notifications'); notifications.value = pageContent(res.data) }
async function read(id: number) { await http.post(`/api/notifications/${id}/read`); await load() }
async function readAll() { await http.post('/api/notifications/read-all'); await load() }
onMounted(load)
</script>
<template>
  <section>
    <PageHeader :title="t('notification.title')" :description="t('notification.description')" :action-label="t('notification.markAllRead')" @action="readAll" />
    <div class="content-grid">
      <article v-for="item in notifications" :key="item.id" class="thin-card">
        <div class="row-between"><strong>{{ item.title }}</strong><StatusBadge :status="item.read ? 'READ' : 'UNREAD'" /></div>
        <p>{{ item.message }}</p>
        <el-button v-if="!item.read" size="small" @click="read(item.id)">{{ t('notification.markRead') }}</el-button>
      </article>
    </div>
    <EmptyState v-if="!notifications.length" :title="t('notification.emptyTitle')" :description="t('notification.emptyDescription')" />
  </section>
</template>
