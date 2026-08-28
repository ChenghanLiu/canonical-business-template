<template>
  <section data-customer-surface="CustomerRequirementsReservationDetail" data-surface-kind="detail">
    <h1>CustomerRequirementsReservationDetail</h1>
    <p>{{ selected?.name || '待选择' }}</p>
  </section>
</template>

<script setup lang="ts">
import { ref } from 'vue'
const items = ref<Array<{ id: number; name: string }>>([])
const selected = ref<{ id: number; name: string } | null>(null)
const selectedId = ref<number | null>(null)
const draft = ref<{ name: string }>({ name: '' })
const apiRoute = '/api/customer/customer-requirements-reservation-detail'
</script>
