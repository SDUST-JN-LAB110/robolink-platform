<template><img class="device-image" :src="deviceImage(type)" :alt="deviceTypeLabel(type)" /></template>
<script setup lang="ts">
import { deviceImage, deviceTypeLabel } from '@/utils/deviceType'
defineProps<{ type: string }>()
</script>
<style scoped>
.device-image {
  display: block;
  width: var(--device-image-width, 64px);
  height: var(--device-image-height, 48px);
  object-fit: contain;
}
</style>
