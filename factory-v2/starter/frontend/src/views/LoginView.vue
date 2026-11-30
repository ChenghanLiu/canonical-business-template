<script setup lang="ts">
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '../stores/auth'
import { t } from '../locales'
import { appMeta } from '../appMeta'
const error = ref(''), busy = ref(false)
const auth = useAuthStore(), router = useRouter()
const credentials = ref({ username: '', password: '' })
async function login() {
  busy.value = true; error.value = ''
  try { await auth.login(credentials.value.username, credentials.value.password); await router.push('/') }
  catch (e: any) { error.value = e.message || 'Sign in failed' }
  finally { busy.value = false }
}
</script>
<template>
  <main class="identity-example">
    <h1>{{ appMeta.name }}</h1>
    <el-alert v-if="error" :title="error" type="error" :closable="false" />
    <el-form label-position="top" @submit.prevent="login">
      <el-form-item :label="t('auth.username')"><el-input v-model="credentials.username" autocomplete="username" data-testid="login-username" /></el-form-item>
      <el-form-item :label="t('auth.password')"><el-input v-model="credentials.password" type="password" autocomplete="current-password" data-testid="login-password" /></el-form-item>
      <el-button type="primary" native-type="submit" :loading="busy" data-testid="login-submit">{{ t('auth.login') }}</el-button>
    </el-form>
  </main>
</template>
