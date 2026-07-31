import { STREAM_TYPE_LABELS } from '@/config/constants'
import type { StreamType } from '@/types/stream'

export function streamTypeLabel(type: StreamType | string): string {
  return STREAM_TYPE_LABELS[type as StreamType] || type
}

