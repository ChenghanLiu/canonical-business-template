<template>
  <section data-customer-surface="PetSupReqFunc009" data-surface-kind="detail">
    <h1>宠物</h1>
    <p>{{ selected?.name || '待选择' }}</p>
  </section>
</template>

<script setup lang="ts">
import { ref } from 'vue'
const items = ref<Array<{ id: number; name: string }>>([])
const selected = ref<{ id: number; name: string } | null>(null)
const selectedId = ref<number | null>(null)
const draft = ref<{ name: string }>({ name: '' })
const apiRoute = '/api/customer/pet-sup-req-func009'
</script>
