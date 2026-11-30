<script setup lang="ts">
import { computed, ref } from 'vue'
import { Plus, Search, Edit } from '@element-plus/icons-vue'
import PageHeader from '@golden/PageHeader.vue'
import StatusBadge from '@golden/StatusBadge.vue'
const search = ref(''), dialog = ref(false), name = ref(''), enabled = ref(true)
const rows = ref([{name:'Urban access',owner:'Alex Morgan',resources:6,status:'ACTIVE'},{name:'Shared documents',owner:'Sam Rivera',resources:12,status:'ACTIVE'},{name:'Archived fieldwork',owner:'Lee Chen',resources:8,status:'INACTIVE'}])
const filtered = computed(() => rows.value.filter(row => row.name.toLowerCase().includes(search.value.toLowerCase())))
function open(value = '') { name.value = value; dialog.value = true }
</script>
<template>
  <main class="reference-content management-page"><div class="section-title"><PageHeader title="Collections" description="Shared resources and collection visibility." /><el-button type="primary" :icon="Plus" @click="open()">New collection</el-button></div>
    <div class="management-filters"><el-input v-model="search" :prefix-icon="Search" placeholder="Search collections" aria-label="Search collections" /><span class="meta">{{ filtered.length }} collections</span></div>
    <el-table :data="filtered" class="management-table"><el-table-column prop="name" label="Collection" min-width="180" /><el-table-column prop="owner" label="Owner" min-width="140" /><el-table-column prop="resources" label="Resources" width="110" /><el-table-column label="Visibility" width="130"><template #default="{ row }"><StatusBadge :status="row.status" /></template></el-table-column><el-table-column label="Actions" width="90"><template #default="{ row }"><el-tooltip content="Edit collection"><el-button :icon="Edit" aria-label="Edit collection" text @click="open(row.name)" /></el-tooltip></template></el-table-column></el-table>
    <el-dialog v-model="dialog" title="Collection" width="min(480px, 92vw)"><el-form label-position="top"><el-form-item label="Name"><el-input v-model="name" /></el-form-item><el-form-item label="Visible"><el-switch v-model="enabled" /></el-form-item></el-form><template #footer><el-button @click="dialog = false">Cancel</el-button><el-button type="primary" @click="dialog = false">Save</el-button></template></el-dialog>
  </main>
</template>
