import { computed } from 'vue'
import { STREAM_ORDER } from '@/config/constants'
import type { DeviceStream } from '@/types/device'

export function useDeviceStreams(streams: () => DeviceStream[]) {
  const orderedStreams = computed(() => [...streams()].sort((a, b) => STREAM_ORDER.indexOf(a.stream_type) - STREAM_ORDER.indexOf(b.stream_type)))
  const defaultStream = computed(() => orderedStreams.value.find((item) => item.stream_type === 'RGB') || orderedStreams.value[0])
  return { orderedStreams, defaultStream }
}

