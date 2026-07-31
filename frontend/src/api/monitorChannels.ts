import request from './request'
import type { MonitorChannel } from '@/types/monitor'

export const getMonitorChannels = () => request.get<unknown, { data: MonitorChannel[] }>('/monitor-channels')
export const createMonitorChannel = (payload: unknown) => request.post('/admin/monitor-channels', payload)
export const updateMonitorChannel = (id: number, payload: unknown) => request.put(`/admin/monitor-channels/${id}`, payload)
export const deleteMonitorChannel = (id: number) => request.delete(`/admin/monitor-channels/${id}`)
export const batchDeleteMonitorChannels = (ids: number[], current_password: string) =>
  request.post('/admin/monitor-channels/batch-delete', { ids, current_password })
export const previewMonitorImport = (file: File) => {
  const form = new FormData()
  form.append('file', file)
  return request.post('/admin/monitor-channels/import/preview', form)
}
export const confirmMonitorImport = (preview_token: string, duplicate_strategy: string) =>
  request.post('/admin/monitor-channels/import/confirm', { preview_token, duplicate_strategy })

