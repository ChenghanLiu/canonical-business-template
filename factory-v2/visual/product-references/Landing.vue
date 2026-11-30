<script setup lang="ts">
import { ArrowRight, Document, Location } from '@element-plus/icons-vue'
import ProductHero from '@golden/ProductHero.vue'
import SectionHeader from '@golden/SectionHeader.vue'
import StatusBadge from '@golden/StatusBadge.vue'
function open(page: string) { window.location.href = '?page=' + page }
</script>
<template>
  <main class="landing-layout">
    <ProductHero title="Atlas Fieldwork" eyebrow="Your places. Your work." tone="media" image="/reference-assets/fieldwork.jpg" image-alt="Real electric-car charging scene in Stuttgart, by Julian Herzog" description="Discover shared resources and keep today's work in view." primary-label="Continue my work" secondary-label="Explore resources" @primary="open('workflow')" @secondary="open('discovery')">
      <template #status><span class="reference-credit">Photo: <a href="https://commons.wikimedia.org/wiki/File:Car2Go_Charging_Station_Stuttgart_2013_01.jpg">Julian Herzog</a>, <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a> &middot; cropped for display</span></template>
    </ProductHero>
    <section class="reference-content landing-current">
      <div><span class="kicker">Your current work</span><h2>City access study</h2><p>The latest draft is ready for your review.</p></div>
      <StatusBadge status="In progress" /><el-button type="primary" :icon="ArrowRight" @click="open('workflow')">Open study</el-button>
    </section>
    <section class="reference-content supporting-section">
      <SectionHeader title="A useful place to start" description="Resources connected to your current work." />
      <div class="supporting-grid">
        <article><el-icon><Location /></el-icon><h3>Urban access</h3><p>6 shared resources</p><a href="?page=discovery">Browse collection <el-icon><ArrowRight /></el-icon></a></article>
        <article><el-icon><Document /></el-icon><h3>My recent activity</h3><p>North district notes updated yesterday</p><a href="?page=workflow">View activity <el-icon><ArrowRight /></el-icon></a></article>
      </div>
    </section>
  </main>
</template>
