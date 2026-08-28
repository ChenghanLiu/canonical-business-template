<script setup lang="ts">
import { ref } from 'vue'
import { t } from '../../locales'

const props = defineProps<{ items: any[] }>()
const emit = defineEmits<{ reorder: [items: any[]] }>()
const dragIndex = ref<number | null>(null)

function emitOrder(items: any[]) {
  emit('reorder', items.map((entry, sortOrder) => ({ ...entry, sortOrder })))
}

function move(index: number, offset: number) {
  const next = [...props.items]
  const target = index + offset
  if (target < 0 || target >= next.length) return
  const [item] = next.splice(index, 1)
  next.splice(target, 0, item)
  emitOrder(next)
}

function drop(target: number) {
  if (dragIndex.value === null || dragIndex.value === target) return
  const next = [...props.items]
  const [item] = next.splice(dragIndex.value, 1)
  next.splice(target, 0, item)
  dragIndex.value = null
  emitOrder(next)
}
</script>
<template>
  <div class="sortable-list">
    <div
      v-for="(item, index) in items"
      :key="item.id || index"
      class="sortable-row"
      :class="{ 'sortable-row--dragging': dragIndex === index }"
      draggable="true"
      @dragstart="dragIndex = index"
      @dragend="dragIndex = null"
      @dragover.prevent
      @drop="drop(index)"
    >
      <span>{{ index + 1 }}</span><strong>{{ item.caption || item.originalName || item.name }}</strong>
      <div><el-button size="small" @click="move(index, -1)">{{ t('media.moveUp') }}</el-button><el-button size="small" @click="move(index, 1)">{{ t('media.moveDown') }}</el-button></div>
    </div>
  </div>
</template>
