<template>
  <a-card title="实时视频流" class="soft-card stream-card" size="small">
    <template #extra>
      <div class="stream-extra"><span>协议：HTTP/WebRTC</span><a-tag color="success"><span class="live-dot" />LIVE</a-tag></div>
    </template>
    <a-segmented v-if="streams.length" v-model:value="activeId" :options="options" block class="stream-tabs" />
    <div class="player-shell">
      <StreamPlayer :stream-id="activeId || undefined" />
    </div>
  </a-card>
</template>
<script setup lang="ts">
import { computed, ref, watch } from 'vue'
import StreamPlayer from '@/components/common/StreamPlayer.vue'
import { streamTypeLabel } from '@/utils/stream'
import type { DeviceStream } from '@/types/device'

const props = defineProps<{ streams: DeviceStream[] }>()
const activeId = ref<number>()
const options = computed(() => props.streams.map((item) => ({ label: streamTypeLabel(item.stream_type), value: item.id })))
watch(() => props.streams, (streams) => { activeId.value = (streams.find((s) => s.stream_type === 'RGB') || streams[0])?.id }, { immediate: true })
</script>
<style scoped>
.stream-card {
  flex: 1;
  min-height: 0;
  border: 1px solid #e8eef7;
  border-radius: 10px;
  box-shadow: var(--dashboard-card-shadow);
  overflow: hidden;
}
.stream-card :deep(.ant-card-head) { min-height: 46px; padding: 0 18px; border-bottom: 0; }
.stream-card :deep(.ant-card-head-title) { padding: 14px 0 4px; font-size: 16px; font-weight: 800; }
.stream-card :deep(.ant-card-extra) { padding: 11px 0 0; }
.stream-card :deep(.ant-card-body) { height: calc(100% - 46px); padding: 6px 14px 14px; display: flex; flex-direction: column; gap: 10px; }
.stream-extra { display: flex; align-items: center; gap: 18px; color: #344054; font-size: 13px; }
.live-dot { width: 8px; height: 8px; display: inline-block; margin-right: 6px; border-radius: 50%; background: #12b76a; }
.stream-tabs :deep(.ant-segmented-item) { height: 40px; display: flex; align-items: center; justify-content: center; }
.stream-tabs :deep(.ant-segmented-item-selected) { color: #fff; background: #1677ff; }
.player-shell { flex: 1; min-height: 0; overflow: hidden; border-radius: 8px; }
</style>
