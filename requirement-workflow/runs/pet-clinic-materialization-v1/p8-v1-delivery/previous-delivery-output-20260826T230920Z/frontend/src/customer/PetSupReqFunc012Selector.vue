<template>
  <section data-customer-surface="PetSupReqFunc012" data-surface-kind="selector">
    <h1>宠物</h1>
    <select v-model="selectedId">
      <option v-for="item in items" :key="item.id" :value="item.id">{{ item.name }}</option>
    </select>
  </section>
</template>

<script setup lang="ts">
import { ref } from 'vue'
const items = ref<Array<{ id: number; name: string }>>([])
const selected = ref<{ id: number; name: string } | null>(null)
const selectedId = ref<number | null>(null)
const draft = ref<{ name: string }>({ name: '' })
const apiRoute = '/api/customer/pet-sup-req-func012'
</script>
