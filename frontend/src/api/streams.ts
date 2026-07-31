import request from './request'
import type { PlaybackConfig } from '@/types/stream'

export const getDeviceStreamPlayback = (id: number) =>
  request.post<unknown, { data: PlaybackConfig }>(`/playback/device-streams/${id}/config`)

export const getMonitorPlayback = (id: number) =>
  request.post<unknown, { data: PlaybackConfig }>(`/playback/monitor-channels/${id}/config`)

