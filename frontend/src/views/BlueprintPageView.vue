<script setup lang="ts">
import { computed } from 'vue'
import { useRoute } from 'vue-router'
import { useAuthStore } from '../stores/auth'
import { generatedRoleNavigation } from '../config/generatedRolePolicy'

const route = useRoute()
const auth = useAuthStore()
const currentPath = computed(() => route.path)
const roles = computed(() => auth.user?.roles || [])
const pageItems = computed(() => generatedRoleNavigation.filter((item) => item.path === currentPath.value))
const visibleItems = computed(() => pageItems.value.filter((item) => roles.value.includes(item.runtimeRole) || roles.value.includes(item.role)))
const primary = computed(() => visibleItems.value[0] || pageItems.value[0])
</script>

<template>
  <section class="blueprint-page">
    <p class="eyebrow">{{ primary?.capabilityId || primary?.targetPage || currentPath }}</p>
    <h1>{{ primary?.label || currentPath }}</h1>
    <div class="metric-grid">
      <article v-for="item in visibleItems" :key="item.runtimeRole + item.path + item.navId" class="metric-card">
        <span>{{ item.navId || item.targetPage }}</span>
        <strong>{{ item.label }}</strong>
        <small>{{ item.capabilityId }}</small>
      </article>
    </div>
  </section>
</template>
