<script setup lang="ts">
import { t } from '../locales'
</script>

<template>
  <main class="login-page">
    <section class="login-panel">
      <h1>{{ t('states.accessDeniedTitle') }}</h1>
      <p>{{ t('states.accessDeniedMessage') }}</p>
      <div class="row-between">
        <el-button type="primary" @click="$router.push('/')">{{ t('navigation.home') }}</el-button>
        <el-button @click="$router.back()">{{ t('actions.back') }}</el-button>
      </div>
    </section>
  </main>
</template>
