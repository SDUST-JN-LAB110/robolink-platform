<template>
  <div class="player" :class="{ compact }">
    <div v-if="!hasPlayableSource" class="player-empty">
      <div class="empty-orbit">
        <VideoCameraOutlined />
      </div>
      <div class="empty-title">{{ emptyText }}</div>
      <div class="empty-subtitle">请选择已配置视频流的设备或在后台添加通道</div>
    </div>
    <template v-else>
      <video
        ref="videoRef"
        class="full-video"
        autoplay
        muted
        playsinline
        :controls="controls"
        @loadeddata="emitStatus('playing')"
        @playing="emitStatus('playing')"
        @error="emitStatus('error')"
      />
      <div v-if="error" class="player-alert">
        <div class="player-error">
          <CloseCircleOutlined />
          <span>{{ errorText }}</span>
        </div>
        <a-button v-if="!compact" type="primary" @click="connect">重新连接</a-button>
      </div>
    </template>
  </div>
</template>

<script setup lang="ts">
import { computed, nextTick, onBeforeUnmount, watch, ref } from 'vue'
import { CloseCircleOutlined, VideoCameraOutlined } from '@ant-design/icons-vue'
import { getDeviceStreamPlayback, getMonitorPlayback } from '@/api/streams'
import { useStreamPlayer } from '@/composables/useStreamPlayer'
import type { PlaybackConfig } from '@/types/stream'

const props = withDefaults(defineProps<{
  streamId?: number
  monitorChannelId?: number
  directConfig?: PlaybackConfig
  controls?: boolean
  compact?: boolean
}>(), {
  streamId: undefined,
  monitorChannelId: undefined,
  directConfig: undefined,
  controls: true,
  compact: false,
})
const emit = defineEmits<{ 'playback-status': [status: 'idle' | 'loading' | 'playing' | 'error'] }>()
const videoRef = ref<HTMLVideoElement>()
const { error, close, playWebrtc } = useStreamPlayer()
const hasPlayableSource = computed(() => Boolean(props.streamId || props.monitorChannelId || props.directConfig))
const emptyText = computed(() => props.monitorChannelId ? '当前监控通道未配置视频流' : '当前设备未配置视频流')
const errorText = computed(() => props.compact ? '播放失败，检查流地址' : error.value)
let currentConfig: PlaybackConfig | null = null

function emitStatus(status: 'idle' | 'loading' | 'playing' | 'error') {
  emit('playback-status', status)
}

async function loadConfig() {
  if (props.directConfig) return props.directConfig
  if (props.streamId) return (await getDeviceStreamPlayback(props.streamId)).data
  if (props.monitorChannelId) return (await getMonitorPlayback(props.monitorChannelId)).data
  return null
}

async function connect() {
  close()
  error.value = ''
  emitStatus(hasPlayableSource.value ? 'loading' : 'idle')
  await nextTick()
  if (!videoRef.value) return
  try {
    currentConfig = await loadConfig()
    if (!currentConfig) {
      emitStatus('idle')
      return
    }
    if (currentConfig.protocol === 'HTTP') {
      videoRef.value.srcObject = null
      videoRef.value.src = currentConfig.url
      videoRef.value.muted = true
      await videoRef.value.play()
    } else {
      await playWebrtc(videoRef.value, currentConfig)
    }
  } catch {
    error.value = '视频播放失败，请检查流地址、协议或账号密码配置'
    emitStatus('error')
  }
}

watch(() => [props.streamId, props.monitorChannelId, props.directConfig?.url], connect, { immediate: true })
onBeforeUnmount(() => { currentConfig = null; emitStatus('idle'); close() })
</script>

<style scoped>
.player {
  position: relative;
  width: 100%;
  height: 100%;
  min-height: 220px;
  display: grid;
  place-items: center;
  background: #111827;
  border-radius: 8px;
  overflow: hidden;
}
.player.compact {
  min-height: 0;
  border-radius: inherit;
}
.player.compact::before {
  opacity: .35;
}
.player.compact .player-empty {
  width: 78%;
  min-height: 72px;
  gap: 6px;
  border-radius: 10px;
}
.player.compact .empty-orbit {
  width: 28px;
  height: 28px;
  font-size: 14px;
  box-shadow: 0 0 0 5px rgba(22,119,255,.035);
}
.player.compact .empty-title {
  font-size: 12px;
}
.player.compact .empty-subtitle {
  display: none;
}
.player::before {
  content: "";
  position: absolute;
  inset: 0;
  background:
    linear-gradient(90deg, rgba(80, 143, 216, .08) 1px, transparent 1px),
    linear-gradient(0deg, rgba(80, 143, 216, .08) 1px, transparent 1px),
    radial-gradient(circle at 50% 35%, rgba(22,119,255,.18), transparent 45%);
  background-size: 42px 42px, 42px 42px, auto;
  opacity: .55;
}
.player-empty {
  position: relative;
  z-index: 1;
  width: min(360px, 72%);
  min-height: 190px;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 12px;
  border: 1px solid rgba(126, 172, 226, .22);
  border-radius: 14px;
  background: linear-gradient(180deg, rgba(255,255,255,.06), rgba(255,255,255,.025));
  box-shadow: inset 0 0 0 1px rgba(255,255,255,.035), 0 18px 48px rgba(0,0,0,.18);
}
.empty-orbit {
  width: 64px;
  height: 64px;
  display: grid;
  place-items: center;
  border-radius: 50%;
  color: #8fc6ff;
  font-size: 28px;
  background: rgba(22,119,255,.12);
  box-shadow: 0 0 0 10px rgba(22,119,255,.035), 0 0 28px rgba(22,119,255,.20);
}
.empty-title {
  color: rgba(255,255,255,.88);
  font-size: 16px;
  font-weight: 700;
}
.empty-subtitle {
  color: rgba(214,226,242,.58);
  font-size: 13px;
}
.player-alert { position: absolute; left: 12px; right: 12px; bottom: 12px; display: flex; gap: 8px; align-items: center; }
.player-error {
  flex: 1;
  min-width: 0;
  min-height: 36px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  padding: 8px 12px;
  color: rgba(255,255,255,.88);
  font-size: 13px;
  font-weight: 600;
  line-height: 1.35;
  text-align: center;
  border: 1px solid rgba(255, 77, 79, .30);
  border-radius: 10px;
  background: rgba(20, 28, 43, .72);
  box-shadow: inset 0 0 0 1px rgba(255,255,255,.04);
  backdrop-filter: blur(8px);
}
.player-error :deep(.anticon) {
  flex: none;
  color: #ff6b6d;
}
.player.compact .player-alert {
  inset: 0;
  display: grid;
  place-items: center;
  padding: 10px;
}
.player.compact .player-error {
  width: auto;
  max-width: 84%;
  min-height: 30px;
  padding: 7px 10px;
  gap: 6px;
  border-radius: 999px;
  font-size: 12px;
  white-space: nowrap;
}
</style>
