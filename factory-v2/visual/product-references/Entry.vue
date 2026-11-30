<script setup lang="ts">
import { ref } from 'vue'
import { ArrowRight, Document, CircleCheck } from '@element-plus/icons-vue'
import ProductHero from '@golden/ProductHero.vue'
const username = ref('alex@example.test'), password = ref(''), submitted = ref(false)
</script>
<template>
  <main class="entry-layout">
    <div class="entry-identity">
      <ProductHero title="Atlas Fieldwork" eyebrow="Your workspace" tone="dark" description="The places you explore. The work you move forward. One clear view of what matters today.">
        <template #status><div class="entry-context"><el-icon><Document /></el-icon><span>Projects, shared resources and your current work</span></div></template>
      </ProductHero>
      <div class="entry-foot"><el-icon><CircleCheck /></el-icon><span>Your next task, ready when you are.</span></div>
    </div>
    <section class="entry-form">
      <span class="kicker">Your account</span><h2>Welcome back</h2><p>Continue your work in Atlas.</p>
      <el-form label-position="top" @submit.prevent="submitted = true">
        <el-form-item label="Email"><el-input v-model="username" autocomplete="username" /></el-form-item>
        <el-form-item label="Password"><el-input v-model="password" type="password" show-password autocomplete="current-password" /></el-form-item>
        <el-button native-type="submit" type="primary" :icon="ArrowRight">Sign in</el-button>
      </el-form>
      <p v-if="submitted" role="status">Reference sign-in selected.</p>
      <div class="entry-account">New to Atlas? <el-button text>Request an account</el-button></div>
    </section>
  </main>
</template>
