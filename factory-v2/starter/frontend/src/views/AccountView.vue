<script setup lang="ts">
import { reactive, ref } from 'vue'
import { ElMessage, type FormInstance } from 'element-plus'
import { http } from '../api/http'
import { useAuthStore } from '../stores/auth'
import { useRouter } from 'vue-router'
import PageHeader from '../components/ui/PageHeader.vue'
import FormSection from '../components/ui/FormSection.vue'
import StatusBadge from '../components/ui/StatusBadge.vue'
import ErrorState from '../components/ui/ErrorState.vue'
import { t } from '../locales'
const auth = useAuthStore()
const router = useRouter()
function logout() { auth.logout(); router.push('/login') }
const form = ref<FormInstance>()
const password = reactive({ oldPassword: '', newPassword: '' })
const busy = ref(false), error = ref('')
const rules = {
  oldPassword: [{ required: true, message: 'Enter your current password', trigger: 'blur' }],
  newPassword: [{ required: true, min: 8, max: 72, message: 'Use 8 to 72 characters', trigger: 'blur' }]
}
async function changePassword() {
  if (busy.value || !await form.value?.validate().catch(() => false)) return
  busy.value = true
  error.value = ''
  try {
    await http.put('/api/auth/password', password)
    form.value?.resetFields()
    ElMessage.success('Password updated')
  } catch (e: any) { error.value = e.message || 'Unable to update password' }
  finally { busy.value = false }
}
</script>
<template>
  <main class="identity-example">
    <PageHeader :title="t('account.title')" :description="auth.user?.displayName" />
    <p data-testid="account-name">{{ auth.user?.displayName }}</p>
    <router-link v-if="auth.can('USER_MANAGE')" data-testid="nav-/users" to="/users">Users</router-link>
    <el-button data-testid="logout" @click="logout">Sign out</el-button>
    <div>
      <FormSection title="Profile">
        <StatusBadge :status="auth.user?.enabled ? 'Active' : 'Disabled'" :tone="auth.user?.enabled ? 'success' : 'danger'" />
        <el-descriptions :column="1" data-testid="account-details">
          <el-descriptions-item label="Name">{{ auth.user?.displayName }}</el-descriptions-item>
          <el-descriptions-item label="Username">{{ auth.user?.username }}</el-descriptions-item>
          <el-descriptions-item label="Email">{{ auth.user?.email }}</el-descriptions-item>
          <el-descriptions-item label="Roles">{{ auth.user?.roles.join(', ') }}</el-descriptions-item>
        </el-descriptions>
      </FormSection>
      <FormSection title="Security">
        <ErrorState v-if="error" :message="error" />
        <el-form ref="form" :model="password" :rules="rules" label-position="top" @submit.prevent="changePassword">
          <el-form-item label="Current password" prop="oldPassword">
            <el-input v-model="password.oldPassword" type="password" show-password autocomplete="current-password" data-testid="current-password" />
          </el-form-item>
          <el-form-item label="New password" prop="newPassword">
            <el-input v-model="password.newPassword" type="password" show-password autocomplete="new-password" data-testid="new-password" />
          </el-form-item>
          <el-button type="primary" native-type="submit" :loading="busy" data-testid="change-password">Change password</el-button>
        </el-form>
      </FormSection>
    </div>
  </main>
</template>
