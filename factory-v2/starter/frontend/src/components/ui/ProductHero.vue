<script setup lang="ts">
import { computed, ref, watch } from 'vue'
import { ArrowRight } from '@element-plus/icons-vue'
import { getHeroMedia } from '../../presentation/hero-media'

const props = defineProps<{
  title: string; identity?: string; eyebrow?: string; description?: string; image?: string; imageAlt?: string
  tone?: 'light' | 'dark' | 'media'
  mediaSlot?: string
  primaryLabel?: string; secondaryLabel?: string; stats?: { label: string; value: string | number }[]
}>()
defineEmits<{ primary: []; secondary: [] }>()
const slotMedia = computed(() => props.image ? undefined : getHeroMedia(props.mediaSlot))
const source = computed(() => props.image || slotMedia.value?.localPath)
const failed = ref(false)
watch(source, () => { failed.value = false })
const localImage = computed(() => !failed.value && source.value && (
  /^(?:\/(?!\/)|\.{1,2}\/)/.test(source.value) ||
  /^data:image\/(?:png|jpeg|webp);base64,[A-Za-z0-9+/=]+$/.test(source.value)
) ? source.value : undefined)
const surfaceTone = computed(() => props.tone || (localImage.value ? 'media' : 'light'))
</script>

<template>
  <section class="product-hero" :class="{ 'product-hero--image': localImage }" :data-tone="surfaceTone" :data-media-slot="mediaSlot">
    <img v-if="localImage" class="product-hero__image" :src="localImage" :alt="imageAlt || ''" @error="failed = true" />
    <div class="product-hero__body">
      <div class="product-hero__copy">
        <span v-if="eyebrow" class="eyebrow">{{ eyebrow }}</span>
        <strong v-if="identity" class="product-hero__identity">{{ identity }}</strong>
        <h1>{{ title }}</h1>
        <p v-if="description">{{ description }}</p>
        <div v-if="$slots.actions || primaryLabel || secondaryLabel" class="product-hero__actions">
          <slot name="actions">
            <el-button v-if="primaryLabel" class="product-hero__primary" type="primary" :icon="ArrowRight" @click="$emit('primary')">{{ primaryLabel }}</el-button>
            <el-button v-if="secondaryLabel" class="product-hero__secondary" plain @click="$emit('secondary')">{{ secondaryLabel }}</el-button>
          </slot>
        </div>
      </div>
      <dl v-if="stats?.length" class="product-hero__stats">
        <div v-for="stat in stats" :key="stat.label"><dt>{{ stat.label }}</dt><dd>{{ stat.value }}</dd></div>
      </dl>
      <div v-if="$slots.status" class="product-hero__status"><slot name="status" /></div>
    </div>
    <p v-if="localImage && slotMedia" class="product-hero__credit"><a :href="slotMedia.provenance" target="_blank" rel="noopener noreferrer">{{ slotMedia.purpose === 'representative' ? 'Representative image / Source and license' : 'Image source and license' }}</a></p>
  </section>
</template>

<style scoped>
.product-hero[data-tone] {
  --hero-surface: var(--ui-hero-bg, var(--color-subtle));
  --hero-ink: var(--ui-hero-text, var(--color-text));
  --hero-action: var(--ui-header, var(--color-secondary));
  --hero-action-ink: var(--ui-header-text, var(--color-surface));
  position: relative; isolation: isolate; overflow: hidden; min-width: 0;
  background: var(--hero-surface); color: var(--hero-ink);
}
.product-hero[data-tone="dark"], .product-hero[data-tone="media"] {
  --hero-surface: var(--ui-header, var(--color-secondary));
  --hero-ink: var(--ui-header-text, var(--color-surface));
  --hero-action: var(--ui-header-text, var(--color-surface));
  --hero-action-ink: var(--ui-header, var(--color-secondary));
}
.product-hero__image { position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; object-position: 75% center; z-index: -1; }
.product-hero__body { position: relative; padding: 48px; display: grid; gap: 28px; min-width: 0; min-height: 340px; align-content: center; background: var(--hero-surface); }
.product-hero--image .product-hero__body { width: 44%; min-height: 420px; }
.product-hero__copy { max-width: 760px; min-width: 0; }
.product-hero .eyebrow { display: block; color: var(--hero-ink); font-size: 12px; font-weight: 600; letter-spacing: 0; }
.product-hero__identity { display: block; margin-top: 12px; color: var(--hero-ink); font-size: 18px; font-weight: 650; }
.product-hero h1 { margin: 12px 0 18px; color: var(--hero-ink); font-size: 44px; font-weight: 750; line-height: 1.16; letter-spacing: 0; text-wrap: balance; overflow-wrap: anywhere; line-break: strict; }
.product-hero p { margin: 0; max-width: 600px; color: var(--hero-ink); font-size: 16px; line-height: 1.7; text-wrap: pretty; }
.product-hero__actions { display: flex; flex-wrap: wrap; gap: 12px; margin-top: 28px; }
.product-hero__actions :deep(.el-button) { margin: 0; min-height: 44px; max-width: 100%; height: auto; padding: 12px 18px; border-radius: 6px; }
.product-hero__actions :deep(.el-button--primary:not(.is-disabled)) {
  --el-button-bg-color: var(--hero-action); --el-button-text-color: var(--hero-action-ink);
  --el-button-border-color: var(--hero-action); --el-button-hover-bg-color: var(--hero-action);
  --el-button-hover-text-color: var(--hero-action-ink); --el-button-hover-border-color: var(--hero-action);
  --el-button-active-bg-color: var(--hero-action); --el-button-active-text-color: var(--hero-action-ink);
  background: var(--hero-action); color: var(--hero-action-ink); border-color: var(--hero-action);
}
.product-hero__actions :deep(.el-button:not(.el-button--primary):not(.el-button--danger):not(.is-disabled)) {
  --el-button-hover-bg-color: var(--hero-surface); --el-button-hover-text-color: var(--hero-ink);
  --el-button-hover-border-color: var(--hero-ink); background: var(--hero-surface);
  color: var(--hero-ink); border-color: var(--hero-ink);
}
.product-hero__actions :deep(.el-button span) { white-space: normal; overflow-wrap: anywhere; }
.product-hero__stats { display: flex; flex-wrap: wrap; gap: 20px 36px; padding-top: 20px; border-top: 1px solid color-mix(in srgb, var(--hero-ink), transparent 65%); margin: 0; }
.product-hero__stats div { min-width: 100px; max-width: 100%; }
.product-hero dt { font-size: 13px; color: var(--hero-ink); overflow-wrap: anywhere; }
.product-hero dd { margin: 6px 0 0; font-size: 24px; font-weight: 650; overflow-wrap: anywhere; }
.product-hero__status { color: var(--hero-ink); font-size: 14px; }
.product-hero__credit { position: relative; margin: 0; padding: 8px 16px; font-size: 12px; }
.product-hero__credit a { color: inherit; }
@media (max-width: 640px) {
  .product-hero__body { padding: 28px 24px; gap: 20px; min-height: 0; }
  .product-hero h1 { font-size: 32px; }
  .product-hero--image { padding-bottom: 180px; }
  .product-hero--image .product-hero__body { width: 100%; min-height: 0; }
  .product-hero__image { top: auto; height: 180px; object-position: center; }
  .product-hero__stats { gap: 18px 24px; }
}
</style>
