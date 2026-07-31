<template>
  <a-card title="视频监控" class="soft-card monitor-card" size="small">
    <template #extra>
      <div class="monitor-actions">
        <a-button size="small" type="primary" @click="togglePlayback">
          <PauseCircleOutlined v-if="isPlaying" />
          <PlayCircleOutlined v-else />
          {{ isPlaying ? '暂停' : '播放' }}
        </a-button>
        <a-segmented v-model:value="mode" :options="[{label:'单路',value:1},{label:'四路',value:4}]" size="small" />
        <a-button size="small"><FullscreenOutlined />全屏</a-button>
      </div>
    </template>
    <div class="monitor-grid" :class="{ four: mode === 4 }">
      <div v-for="item in visibleChannels" :key="item.id" :ref="(el) => setCardRef(item.id, el)" class="monitor-item" @click="open(item)">
        <div class="preview-box">
          <StreamPlayer
            v-if="isPlaying"
            :monitor-channel-id="item.id"
            :controls="false"
            compact
            @playback-status="setPlaybackStatus(item.id, $event)"
          />
          <img
            v-else-if="previewUrls[item.id] && !previewFailed[item.id]"
            :src="previewUrls[item.id]"
            alt="监控预览"
            @load="handlePreviewImageLoad(item.id, $event)"
            @error="markPreviewFailed(item.id)"
          >
          <span v-else><VideoCameraOutlined />{{ previewFailed[item.id] ? '预览暂不可用' : '加载预览中' }}</span>
        </div>
        <div class="monitor-caption">
          <span class="online-dot" :class="{ offline: isChannelOffline(item.id) }" />
          {{ item.monitor_name }}
        </div>
      </div>
    </div>
    <div class="monitor-pager">
      <a-button shape="circle" size="small" :disabled="pageIndex === 0" @click="prevPage"><LeftOutlined /></a-button>
      <button
        v-for="page in pageCount"
        :key="page"
        class="dot"
        :class="{ active: pageIndex === page - 1 }"
        type="button"
        :aria-label="`第 ${page} 页`"
        @click="goPage(page - 1)"
      />
      <a-button shape="circle" size="small" :disabled="pageIndex >= pageCount - 1" @click="nextPage"><RightOutlined /></a-button>
    </div>
    <a-modal v-model:open="modalOpen" :title="active?.monitor_name" width="900px" destroy-on-close :footer="null" :after-close="refreshActivePreview">
      <div class="modal-player"><StreamPlayer v-if="active" :monitor-channel-id="active.id" /></div>
    </a-modal>
  </a-card>
</template>
<script setup lang="ts">
import { computed, nextTick, onBeforeUnmount, ref, watch } from 'vue'
import { FullscreenOutlined, LeftOutlined, PauseCircleOutlined, PlayCircleOutlined, RightOutlined, VideoCameraOutlined } from '@ant-design/icons-vue'
import StreamPlayer from '@/components/common/StreamPlayer.vue'
import type { MonitorChannel } from '@/types/monitor'

const props = defineProps<{ channels: MonitorChannel[] }>()
const mode = ref(4)
const pageIndex = ref(0)
const isPlaying = ref(false)
const modalOpen = ref(false)
const active = ref<MonitorChannel | null>(null)
const pageSize = computed(() => mode.value === 4 ? 4 : 1)
const pageCount = computed(() => Math.max(1, Math.ceil(props.channels.length / pageSize.value)))
const visibleChannels = computed(() => {
  const start = pageIndex.value * pageSize.value
  return props.channels.slice(start, start + pageSize.value)
})
const base = import.meta.env.VITE_API_BASE_URL
const previewUrls = ref<Record<number, string>>({})
const previewFailed = ref<Record<number, boolean>>({})
const playbackStatus = ref<Record<number, 'idle' | 'loading' | 'playing' | 'error'>>({})
const cardRefs = new Map<number, Element>()
let observer: IntersectionObserver | null = null

function previewUrl(id: number, refresh = false) {
  const query = new URLSearchParams({ frame: '10' })
  if (refresh) {
    query.set('refresh', 'true')
    query.set('_t', String(Date.now()))
  }
  return `${base}/monitor-channels/${id}/preview?${query.toString()}`
}
function open(item: MonitorChannel) {
  if (isPlaying.value) {
    isPlaying.value = false
    visibleChannels.value.forEach((channel) => void refreshPreview(channel.id))
  }
  active.value = item
  modalOpen.value = true
}
function goPage(index: number) { pageIndex.value = Math.min(Math.max(index, 0), pageCount.value - 1) }
function prevPage() { goPage(pageIndex.value - 1) }
function nextPage() { goPage(pageIndex.value + 1) }
function setPlaybackStatus(id: number, status: 'idle' | 'loading' | 'playing' | 'error') {
  playbackStatus.value[id] = status
}
function isChannelOffline(id: number) {
  if (isPlaying.value) return playbackStatus.value[id] !== 'playing'
  return !previewUrls.value[id] || previewFailed.value[id]
}
function togglePlayback() {
  isPlaying.value = !isPlaying.value
  if (isPlaying.value) {
    visibleChannels.value.forEach((item) => {
      playbackStatus.value[item.id] = 'loading'
    })
  }
  if (!isPlaying.value) {
    visibleChannels.value.forEach((item) => void refreshPreview(item.id))
  }
}
function markPreviewFailed(id: number) {
  previewFailed.value[id] = true
  const url = previewUrls.value[id]
  if (url) {
    URL.revokeObjectURL(url)
    delete previewUrls.value[id]
  }
}
function handlePreviewImageLoad(id: number, event: Event) {
  const image = event.target
  if (!(image instanceof HTMLImageElement)) return
  if (image.naturalWidth <= 2 || image.naturalHeight <= 2) {
    markPreviewFailed(id)
    return
  }
  previewFailed.value[id] = false
}
function setCardRef(id: number, el: unknown) {
  if (!(el instanceof Element)) {
    cardRefs.delete(id)
    return
  }
  cardRefs.set(id, el)
  observer?.observe(el)
}
async function loadPreview(id: number, refresh = false) {
  if (previewUrls.value[id] || previewFailed.value[id]) return
  await fetchPreview(id, refresh)
}
async function refreshPreview(id: number) {
  const url = previewUrls.value[id]
  if (url) {
    URL.revokeObjectURL(url)
    delete previewUrls.value[id]
  }
  previewFailed.value[id] = false
  await fetchPreview(id, true)
}
async function fetchPreview(id: number, refresh = false) {
  try {
    const token = localStorage.getItem('access_token')
    const response = await fetch(previewUrl(id, refresh), {
      headers: token ? { Authorization: `Bearer ${token}` } : {},
      cache: 'no-store',
    })
    if (!response.ok) throw new Error('preview failed')
    if (response.headers.get('X-Preview-Status') === 'unavailable') throw new Error('preview unavailable')
    const blob = await response.blob()
    previewUrls.value[id] = URL.createObjectURL(blob)
    previewFailed.value[id] = false
  } catch {
    markPreviewFailed(id)
  }
}
function refreshActivePreview() {
  if (!active.value) return
  void refreshPreview(active.value.id)
}
function setupObserver() {
  observer?.disconnect()
  observer = new IntersectionObserver((entries) => {
    entries.forEach((entry) => {
      if (!entry.isIntersecting) return
      const found = [...cardRefs.entries()].find(([, el]) => el === entry.target)
      if (found) void loadPreview(found[0])
      observer?.unobserve(entry.target)
    })
  }, { root: document.querySelector('.monitor-grid'), threshold: 0.1 })
  cardRefs.forEach((el) => observer?.observe(el))
}
watch(visibleChannels, async () => {
  await nextTick()
  setupObserver()
}, { immediate: true })
watch([() => props.channels.length, mode], () => {
  pageIndex.value = Math.min(pageIndex.value, pageCount.value - 1)
})
onBeforeUnmount(() => {
  observer?.disconnect()
  Object.values(previewUrls.value).forEach((url) => URL.revokeObjectURL(url))
})
</script>
<style scoped>
.monitor-card {
  flex: 1;
  min-height: 0;
  border: 1px solid #e8eef7;
  border-radius: 10px;
  box-shadow: var(--dashboard-card-shadow);
  overflow: hidden;
}
.monitor-card :deep(.ant-card-head) { min-height: 48px; padding: 0 18px; border-bottom: 0; }
.monitor-card :deep(.ant-card-head-title) { padding: 14px 0 4px; font-size: 16px; font-weight: 800; }
.monitor-card :deep(.ant-card-extra) { padding: 10px 0 0; }
.monitor-card :deep(.ant-card-body) { height: calc(100% - 48px); padding: 8px 10px 12px; display: flex; flex-direction: column; gap: 8px; overflow: hidden; }
.monitor-actions { display: flex; align-items: center; gap: 10px; }
.monitor-grid { flex: 1; min-height: 0; display: grid; grid-template-columns: 1fr; gap: 10px; overflow: hidden; }
.monitor-grid.four { grid-template-columns: repeat(2, minmax(0, 1fr)); grid-template-rows: repeat(2, minmax(0, 1fr)); }
.monitor-item { position: relative; min-height: 0; border-radius: 7px; cursor: pointer; overflow: hidden; background: #111827; }
.preview-box { width: 100%; height: 100%; display: grid; place-items: center; color: rgba(255,255,255,.78); background: linear-gradient(135deg, #64748b, #111827); overflow: hidden; font-size: 12px; }
.preview-box span { display: inline-flex; align-items: center; gap: 6px; }
.preview-box img { width: 100%; height: 100%; object-fit: cover; }
.monitor-caption { position: absolute; left: 10px; bottom: 8px; display: inline-flex; align-items: center; gap: 5px; color: #fff; font-size: 12px; text-shadow: 0 1px 2px rgba(0,0,0,.45); }
.online-dot { width: 7px; height: 7px; border-radius: 50%; background: #12b76a; box-shadow: 0 0 0 2px rgba(18,183,106,.16); }
.online-dot.offline { background: #ff4d4f; box-shadow: 0 0 0 2px rgba(255,77,79,.18); }
.monitor-pager { height: 28px; display: flex; align-items: center; justify-content: center; gap: 12px; }
.dot { width: 9px; height: 9px; padding: 0; border: 0; border-radius: 50%; background: #cbd5e1; cursor: pointer; }
.dot.active { background: #1677ff; }
.modal-player { height: 520px; }
</style>
