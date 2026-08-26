<script setup lang="ts">
import { computed, reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { useAuthStore } from '../stores/auth'
import { classifyAuthError, http } from '../api/http'
import { appMeta } from '../appMeta'
import { t } from '../locales'
import { apiMessage } from '../utils/presentation'
import { activeUiDna, mediaEnabled } from '../config/uiDna'
import { defaultRouteFor } from '../config/surfacePolicy'
import { generatedDemoAccounts } from '../config/generatedRolePolicy'
const auth = useAuthStore()
const router = useRouter()
const dna = activeUiDna
const splitAuth = computed(() => dna.auth.archetype === 'SPLIT_MEDIA')
const authMediaUrl = import.meta.env.VITE_AUTH_LOGIN_MEDIA_URL || dna.auth.mediaUrl || ''
const form = reactive({ username: 'admin', password: 'admin123' })
const registerMode = ref(false)
const register = reactive({ username: '', email: '', password: '', displayName: '' })
async function submit() {
  try { await auth.login(form.username, form.password); router.push(defaultRouteFor(auth)) }
  catch (e: any) {
    const authClass = e?.authErrorClass || classifyAuthError(e, 'LOGIN')
    ElMessage.error(authClass === 'BAD_CREDENTIALS' ? t('auth.badCredentials') : (apiMessage(e) || t('auth.loginFailed')))
  }
}
async function submitRegister() {
  if (!register.username || !register.email || register.password.length < 6 || !register.displayName) return ElMessage.error(t('auth.registrationRequired'))
  try {
    await http.post('/api/auth/register', register)
    ElMessage.success(t('auth.accountCreated'))
    form.username = register.username
    form.password = register.password
    registerMode.value = false
  } catch (e: any) { ElMessage.error(apiMessage(e) || t('auth.registrationFailed')) }
}
</script>
<template>
  <main class="login-page" :class="{ 'login-page--split': splitAuth }">
    <section v-if="splitAuth" class="login-media-panel">
      <img v-if="authMediaUrl && mediaEnabled(dna.auth.mediaIntensity)" :src="authMediaUrl" :alt="t('auth.mediaAlt')" />
      <div v-else class="placeholder placeholder--hero">{{ t('auth.mediaAlt') }}</div>
      <div class="login-media-panel__copy">
        <span>{{ t('auth.mediaEyebrow') }}</span>
        <strong>{{ t('auth.mediaStatement') }}</strong>
      </div>
    </section>
    <section class="login-panel">
      <h1>{{ appMeta.name }}</h1>
      <p>{{ appMeta.subtitle }}</p>
      <el-form v-if="!registerMode" label-position="top" @submit.prevent="submit">
        <el-form-item :label="t('auth.username')"><el-input v-model="form.username" /></el-form-item>
        <el-form-item :label="t('auth.password')"><el-input v-model="form.password" type="password" show-password /></el-form-item>
        <div class="demo-accounts">
          <strong>{{ t('auth.localDemoAccounts') }}</strong>
          <template v-if="generatedDemoAccounts.length">
            <span v-for="account in generatedDemoAccounts" :key="account.role">{{ account.displayName }}: {{ account.username }} / {{ account.password }}</span>
          </template>
          <template v-else>
            <span>admin / admin123</span>
            <span>staff / staff123</span>
            <span>user / user123</span>
          </template>
        </div>
        <el-button type="primary" size="large" @click="submit">{{ t('auth.login') }}</el-button>
        <el-button text @click="registerMode = true">{{ t('auth.createLocalAccount') }}</el-button>
      </el-form>
      <el-form v-else label-position="top" @submit.prevent="submitRegister">
        <el-form-item :label="t('auth.username')"><el-input v-model="register.username" /></el-form-item>
        <el-form-item :label="t('auth.email')"><el-input v-model="register.email" /></el-form-item>
        <el-form-item :label="t('auth.displayName')"><el-input v-model="register.displayName" /></el-form-item>
        <el-form-item :label="t('auth.password')"><el-input v-model="register.password" type="password" show-password /></el-form-item>
        <el-button type="primary" size="large" @click="submitRegister">{{ t('auth.register') }}</el-button>
        <el-button text @click="registerMode = false">{{ t('auth.backToLogin') }}</el-button>
      </el-form>
    </section>
  </main>
</template>
