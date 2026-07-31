<template>
  <a-card title="机械狗定位导航" class="soft-card location-card" size="small">
    <template #extra><a-button size="small"><FullscreenOutlined />全屏</a-button></template>
    <canvas ref="canvasRef" width="520" height="260" />
  </a-card>
</template>
<script setup lang="ts">
import { onBeforeUnmount, onMounted, ref, watch } from 'vue'
import { FullscreenOutlined } from '@ant-design/icons-vue'
import sdustMap from '@/assets/sdust_map.png'
import type { DeviceLocation } from '@/types/location'

const props = defineProps<{ locations: DeviceLocation[] }>()
const canvasRef = ref<HTMLCanvasElement>()
const mapImage = new Image()
const mapReady = ref(false)

function drawCoverImage(ctx: CanvasRenderingContext2D, image: HTMLImageElement, width: number, height: number) {
  const imageRatio = image.naturalWidth / image.naturalHeight
  const canvasRatio = width / height
  let sx = 0
  let sy = 0
  let sw = image.naturalWidth
  let sh = image.naturalHeight
  if (imageRatio > canvasRatio) {
    sw = image.naturalHeight * canvasRatio
    sx = (image.naturalWidth - sw) / 2
  } else {
    sh = image.naturalWidth / canvasRatio
    sy = (image.naturalHeight - sh) / 2
  }
  ctx.drawImage(image, sx, sy, sw, sh, 0, 0, width, height)
}

function draw() {
  const canvas = canvasRef.value
  if (!canvas) return
  const ctx = canvas.getContext('2d')
  if (!ctx) return
  const rect = canvas.getBoundingClientRect()
  const width = rect.width || 520
  const height = rect.height || 260
  const dpr = window.devicePixelRatio || 1
  const nextWidth = Math.round(width * dpr)
  const nextHeight = Math.round(height * dpr)
  if (canvas.width !== nextWidth || canvas.height !== nextHeight) {
    canvas.width = nextWidth
    canvas.height = nextHeight
  }
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0)
  ctx.clearRect(0, 0, width, height)
  ctx.fillStyle = '#eaf6ff'
  ctx.fillRect(0, 0, width, height)
  if (mapReady.value) {
    drawCoverImage(ctx, mapImage, width, height)
    ctx.fillStyle = 'rgba(255, 255, 255, .18)'
    ctx.fillRect(0, 0, width, height)
  }
  ctx.fillStyle = '#1677ff'
  ctx.font = '13px sans-serif'
  ctx.textAlign = 'left'
  props.locations.forEach((item) => {
    const x = Math.max(10, Math.min(width - 10, item.x))
    const y = Math.max(10, Math.min(height - 10, item.y))
    ctx.beginPath()
    ctx.arc(x, y, 6, 0, Math.PI * 2)
    ctx.fill()
    ctx.lineWidth = 3
    ctx.strokeStyle = 'rgba(255,255,255,.9)'
    ctx.stroke()
    ctx.fillText(item.device_name, x + 10, y - 8)
  })
}
// 当前 Canvas 仅叠加实时位置点位，暂未实现真实坐标系转换、轨迹、路径规划和导航控制。
function handleResize() { draw() }
onMounted(() => {
  mapImage.onload = () => { mapReady.value = true; draw() }
  mapImage.src = sdustMap
  window.addEventListener('resize', handleResize)
  draw()
})
onBeforeUnmount(() => window.removeEventListener('resize', handleResize))
watch(() => props.locations, draw, { deep: true })
</script>
<style scoped>
.location-card {
  height: 48%;
  min-height: 310px;
  border: 1px solid #e8eef7;
  border-radius: 10px;
  box-shadow: var(--dashboard-card-shadow);
  overflow: hidden;
}
.location-card :deep(.ant-card-head) { min-height: 48px; padding: 0 18px; border-bottom: 0; }
.location-card :deep(.ant-card-head-title) { padding: 14px 0 4px; font-size: 16px; font-weight: 800; }
.location-card :deep(.ant-card-body) { height: calc(100% - 48px); padding: 8px; }
canvas { width: 100%; height: 100%; display: block; border-radius: 2px; }
</style>
