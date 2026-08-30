<script setup lang="ts">
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { Search, Bell } from '@element-plus/icons-vue'
import { appMeta } from '../../appMeta'
import { useAuthStore } from '../../stores/auth'
import { demoNavGroups } from '../../config/demoContent'
import { generatedRoleNavigation } from '../../config/generatedRolePolicy'
import { enabledItems } from '../../config/moduleConfig'
import { canSurface, defaultRouteFor, workspaceKind } from '../../config/surfacePolicy'
import MenuTrigger from './MenuTrigger.vue'
import MegaMenu from './MegaMenu.vue'
import { t } from '../../locales'
defineProps<{ mode?: 'public' | 'admin' }>()
const auth = useAuthStore()
const router = useRouter()
const open = ref(false)
function logout() { auth.logout(); router.push('/') }
function workspaceLabel() {
  const labels = {
    admin: t('navigation.adminDashboard'),
    operations: t('navigation.operations'),
    account: t('navigation.account'),
    worker: t('navigation.assignedWorkspace'),
    home: t('navigation.home')
  }
  return labels[workspaceKind(auth)]
}
function showOperationsLink() {
  return defaultRouteFor(auth) !== '/admin' && (canSurface(auth, 'operations.workspace.view') || canSurface(auth, 'admin.dashboard.view'))
}
function visibleGroups() {
  const roles = auth.user?.roles || []
  const generatedItems = generatedRoleNavigation
    .filter((item) => roles.includes(item.runtimeRole) || roles.includes(item.role))
    .map((item) => ({ label: item.label, path: item.path, description: item.capabilityId || item.targetPage, module: 'BLUEPRINT' }))
  return [
    ...demoNavGroups,
    ...(generatedItems.length ? [{ title: workspaceLabel(), items: generatedItems }] : [])
  ]
    .map((group) => ({ ...group, items: enabledItems(group.items).filter((item: any) => (!item.permission || auth.can(item.permission)) && canSurface(auth, item.capability)) }))
    .filter((group) => group.items.length)
}
</script>
<template>
  <header class="app-header" :class="`app-header--${mode || 'public'}`">
    <MenuTrigger :open="open" @toggle="open = !open" />
    <router-link class="app-identity" :to="mode === 'admin' ? '/admin' : '/'">
      <span class="identity-mark">{{ t('app.name', appMeta.name).slice(0, 1) }}</span>
      <span><strong>{{ mode === 'admin' ? t('app.adminName', appMeta.adminName) : t('app.name', appMeta.name) }}</strong><small>{{ t('app.subtitle', appMeta.subtitle) }}</small></span>
    </router-link>
    <div class="header-actions">
      <button class="icon-button" :aria-label="t('actions.search')" @click="router.push('/resources')"><el-icon><Search /></el-icon></button>
      <button v-if="canSurface(auth, 'notification.read.self')" class="icon-button" :aria-label="t('navigation.notifications')" @click="router.push('/notifications')"><el-icon><Bell /></el-icon></button>
      <el-button v-if="mode !== 'admin'" class="hide-sm" type="primary" @click="router.push('/resources')">{{ t('navigation.explore') }}</el-button>
      <el-button v-if="!auth.isLoggedIn" @click="router.push('/login')">{{ t('auth.login') }}</el-button>
      <el-dropdown v-else>
        <button class="account-chip">{{ auth.user?.displayName || auth.user?.username }}</button>
        <template #dropdown>
          <el-dropdown-menu>
            <el-dropdown-item @click="router.push(defaultRouteFor(auth))">{{ workspaceLabel() }}</el-dropdown-item>
            <el-dropdown-item v-if="canSurface(auth, 'account.center.view')" @click="router.push('/account')">{{ t('navigation.account') }}</el-dropdown-item>
            <el-dropdown-item v-if="canSurface(auth, 'task.execute.assigned')" @click="router.push('/tasks')">{{ t('navigation.assignedWorkspace') }}</el-dropdown-item>
            <el-dropdown-item v-if="showOperationsLink()" @click="router.push('/admin')">{{ t('navigation.operations') }}</el-dropdown-item>
            <el-dropdown-item divided @click="logout">{{ t('auth.logout') }}</el-dropdown-item>
          </el-dropdown-menu>
        </template>
      </el-dropdown>
    </div>
    <MegaMenu :open="open" :groups="visibleGroups()" @close="open = false" />
  </header>
</template>
