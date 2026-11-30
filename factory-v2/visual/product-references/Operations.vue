<script setup lang="ts">
import { ref } from 'vue'
import { ArrowRight } from '@element-plus/icons-vue'
import OperationalHero from '@golden/OperationalHero.vue'
import StatusBadge from '@golden/StatusBadge.vue'
const reviewed = ref(false)
const queue = [{title:'City access study',owner:'Alex Morgan',status:'Awaiting review',tone:'warning'},{title:'Coastal field notes',owner:'Sam Rivera',status:'Awaiting review',tone:'warning'},{title:'Town center survey',owner:'Lee Chen',status:'In progress',tone:'info'}] as const
</script>
<template>
  <main class="reference-content operations-page"><OperationalHero title="Operations" eyebrow="Atlas workspace" summary="Two submissions need review. The rest of today's work is moving." context="Thursday, 1 October" date-time="2026-10-01" action-label="Review submissions" @action="reviewed = true" />
    <section class="operations-metrics"><div class="priority-metric"><span>Awaiting review</span><strong>2</strong><small>Ready for action</small></div><div><span>In progress</span><strong>8</strong><small>Across 3 teams</small></div><div><span>Completed today</span><strong>12</strong><small>Shared and archived</small></div></section>
    <div class="operations-layout"><section><div class="section-title"><h2>Work queue</h2><span class="meta">3 items</span></div><article v-for="item in queue" :key="item.title" class="queue-record"><div><strong>{{ item.title }}</strong><span>{{ item.owner }}</span></div><StatusBadge :status="item.status" :tone="item.tone" /><el-button :icon="ArrowRight" @click="reviewed = true">Review</el-button></article><p v-if="reviewed" role="status">Review selected in this reference.</p></section>
      <aside class="team-context"><h2>Team context</h2><div v-for="team in [{name:'Field team',value:4},{name:'Research',value:3},{name:'Editorial',value:1}]" :key="team.name" class="team-row"><span>{{ team.name }}</span><strong>{{ team.value }} active</strong></div><h3>Recent activity</h3><p>North district notes shared at 09:10.</p><p>Town center survey updated at 08:45.</p></aside>
    </div>
  </main>
</template>
