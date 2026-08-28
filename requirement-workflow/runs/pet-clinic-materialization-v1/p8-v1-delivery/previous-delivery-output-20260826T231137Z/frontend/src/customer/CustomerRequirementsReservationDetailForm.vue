<template>
  <section data-customer-surface="CustomerRequirementsReservationDetail" data-surface-kind="form">
    <h1>CustomerRequirementsReservationDetail</h1>
    <form>
      <input v-model="draft.name" name="name" />
    </form>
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
