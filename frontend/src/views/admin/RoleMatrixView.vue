<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { http } from '../../api/http'
import PageHeader from '../../components/ui/PageHeader.vue'
import LoadingState from '../../components/ui/LoadingState.vue'
import ErrorState from '../../components/ui/ErrorState.vue'
import EmptyState from '../../components/ui/EmptyState.vue'
import { apiMessage } from '../../utils/presentation'
import { t } from '../../locales'
const roles = ref<any[]>([])
const permissions = ref<any[]>([])
const loading = ref(true)
const error = ref('')
onMounted(async () => {
  try {
    const [roleRes, permissionRes] = await Promise.all([
      http.get<any, any>('/api/admin/users/roles'),
      http.get<any, any>('/api/admin/users/permissions')
    ])
    roles.value = roleRes.data || []
    permissions.value = permissionRes.data || []
  } catch (e) { error.value = apiMessage(e) }
  finally { loading.value = false }
})
</script>
<template>
  <section>
    <PageHeader :title="t('admin.roles')" :description="t('admin.roleMatrixDescription')" />
    <LoadingState v-if="loading" />
    <ErrorState v-else-if="error" :message="error" />
    <template v-else>
      <div class="entity-grid">
        <article v-for="role in roles" :key="role.id" class="thin-card">
          <h2>{{ role.name }}</h2>
          <p>{{ role.description }}</p>
          <div class="chip-row"><span v-for="p in role.permissions" :key="p.code" class="status-badge">{{ p.code }}</span></div>
        </article>
      </div>
      <section class="thin-card">
        <h2>{{ t('admin.permissionCatalog') }}</h2>
        <el-table :data="permissions" border>
          <el-table-column prop="code" :label="t('admin.code')" />
          <el-table-column prop="description" :label="t('admin.description')" />
        </el-table>
      </section>
      <EmptyState v-if="!roles.length" :title="t('states.noData')" :description="t('states.emptyDescription')" />
    </template>
  </section>
</template>
