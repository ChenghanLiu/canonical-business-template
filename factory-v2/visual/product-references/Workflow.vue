<script setup lang="ts">
import { ref } from 'vue'
import { ArrowRight, Document } from '@element-plus/icons-vue'
import ContextHero from '@golden/ContextHero.vue'
import StatusBadge from '@golden/StatusBadge.vue'
const note = ref(''), saved = ref(false)
const history = [{title:'North district notes',date:'Yesterday, 16:40',status:'Completed',summary:'Field notes saved and shared.'},{title:'Town center survey',date:'28 September, 11:15',status:'Completed',summary:'Site observations archived.'}]
</script>
<template>
  <main class="reference-content"><ContextHero title="My work" description="City access study is ready for your review." :icon="Document" />
    <div class="workflow-layout">
      <section class="current-work"><div class="record-bottom"><span class="kicker">Current task</span><StatusBadge status="In progress" /></div><h2>City access study</h2><p>Review the shared draft and add your field observations.</p><dl class="work-facts"><div><dt>Assigned to</dt><dd>Alex Morgan</dd></div><div><dt>Updated</dt><dd>Today, 09:20</dd></div><div><dt>Collection</dt><dd>Urban access</dd></div></dl>
        <div class="work-document"><el-icon><Document /></el-icon><div><strong>Shared draft</strong><span>North district observations</span></div><el-button :icon="ArrowRight">Open draft</el-button></div>
        <el-form label-position="top" @submit.prevent="saved = true"><el-form-item label="Your note"><el-input v-model="note" type="textarea" :rows="3" placeholder="Add an observation" /></el-form-item><el-button native-type="submit" type="primary">Save note</el-button><span v-if="saved" class="meta" role="status">Note saved in this reference</span></el-form>
      </section>
      <aside class="personal-history"><h2>Recent work</h2><article v-for="item in history" :key="item.title"><span class="meta">{{ item.date }}</span><h3>{{ item.title }}</h3><p>{{ item.summary }}</p><StatusBadge :status="item.status" tone="success" /></article><el-button text :icon="ArrowRight">View all activity</el-button></aside>
    </div>
  </main>
</template>
