<script setup lang="ts">
import { t } from '../../locales'
defineProps<{ message?: string }>()
</script>
<template><div class="state-box state-box--error"><strong>{{ t('states.failedTitle') }}</strong><span>{{ message || t('states.failedDescription') }}</span></div></template>
