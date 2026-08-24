<script setup lang="ts">
import { computed, nextTick, onMounted, onUnmounted, ref, watch } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '../../stores/auth'
import { t } from '../../locales'
import { canSurface, type SurfaceCapability } from '../../config/surfacePolicy'

export type NavItem = { label: string; path: string; description?: string; permission?: string; capability?: SurfaceCapability }
export type NavGroup = { title: string; items: NavItem[] }
const props = defineProps<{ open: boolean; groups: NavGroup[] }>()
const emit = defineEmits<{ close: [] }>()
const router = useRouter()
const auth = useAuthStore()
const panel = ref<HTMLElement | null>(null)
const closeButton = ref<HTMLButtonElement | null>(null)
const visibleGroups = computed(() => props.groups.map((group) => ({
  ...group,
  items: group.items.filter((item) => (!item.permission || auth.can(item.permission)) && canSurface(auth, item.capability))
})).filter((group) => group.items.length))
function go(path: string) { router.push(path); emit('close') }
function onKey(e: KeyboardEvent) {
  if (e.key === 'Escape') emit('close')
  if (e.key !== 'Tab' || !props.open || !panel.value) return
  const focusables = [...panel.value.querySelectorAll<HTMLElement>('button, [href], input, select, textarea, [tabindex]:not([tabindex="-1"])')]
    .filter((el) => !el.hasAttribute('disabled'))
  if (!focusables.length) return
  const first = focusables[0]
  const last = focusables[focusables.length - 1]
  if (e.shiftKey && document.activeElement === first) {
    e.preventDefault()
    last.focus()
  } else if (!e.shiftKey && document.activeElement === last) {
    e.preventDefault()
    first.focus()
  }
}
watch(() => props.open, async (open) => {
  document.body.classList.toggle('menu-open', open)
  if (open) {
    await nextTick()
    closeButton.value?.focus()
  }
}, { immediate: true })
onMounted(() => window.addEventListener('keydown', onKey))
onUnmounted(() => {
  window.removeEventListener('keydown', onKey)
  document.body.classList.remove('menu-open')
})
</script>
<template>
  <Teleport to="body">
    <transition name="menu-fade">
      <div v-if="open" class="mega-backdrop" @click.self="$emit('close')">
        <nav ref="panel" class="mega-panel" :aria-label="t('navigation.primaryNavigation')">
          <div class="mega-panel__head">
            <span>{{ t('navigation.navigation') }}</span>
            <button ref="closeButton" class="text-button" @click="$emit('close')">{{ t('actions.close') }}</button>
          </div>
          <div class="mega-grid">
            <section v-for="group in visibleGroups" :key="group.title" class="mega-group">
              <h3>{{ group.title }}</h3>
              <button v-for="item in group.items" :key="item.path + item.label" class="mega-link" @click="go(item.path)">
                <strong>{{ item.label }}</strong>
                <span>{{ item.description }}</span>
              </button>
            </section>
          </div>
        </nav>
      </div>
    </transition>
  </Teleport>
</template>
