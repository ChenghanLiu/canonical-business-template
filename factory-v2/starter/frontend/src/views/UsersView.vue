<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { http } from '../api/http'
import PageHeader from '../components/ui/PageHeader.vue'
import DataTable from '../components/ui/DataTable.vue'
import PaginationBar from '../components/ui/PaginationBar.vue'
import FilterBar from '../components/ui/FilterBar.vue'
import ErrorState from '../components/ui/ErrorState.vue'
const rows = ref([]), total = ref(0), page = ref(1), search = ref(''), error = ref(''), busy = ref(false)
async function load() {
  busy.value = true; error.value = ''
  try { const response: any = await http.get('/api/admin/users', { params: { page: page.value - 1, size: 10, q: search.value } }); rows.value = response.data.content; total.value = response.data.totalElements }
  catch (e: any) { error.value = e.message || 'Unable to load users' }
  finally { busy.value = false }
}
onMounted(load)
</script>
<template><PageHeader title="Users" /><FilterBar v-model:search="search" @apply="page = 1; load()" @reset="search = ''; page = 1; load()" /><ErrorState v-if="error" :message="error" /><DataTable v-else :rows="rows" :loading="busy" :columns="[{ label: 'Username', prop: 'username' }, { label: 'Name', prop: 'displayName' }, { label: 'Email', prop: 'email' }]" /><PaginationBar :page="page" :total="total" @change="page = $event; load()" /></template>
