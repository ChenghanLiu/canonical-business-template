<template>
  <section data-customer-surface="PetSupReqFunc006" data-surface-kind="list">
    <h1>宠物</h1>
    <ul>
      <li v-for="item in items" :key="item.id">{{ item.name }}</li>
    </ul>
  </section>
</template>

<script setup lang="ts">
import { ref } from 'vue'
const items = ref<Array<{ id: number; name: string }>>([])
const selected = ref<{ id: number; name: string } | null>(null)
const selectedId = ref<number | null>(null)
const draft = ref<{ name: string }>({ name: '' })
const apiRoute = '/api/customer/pet-sup-req-func006'
</script>
