import request from './request'
import type { Device, DevicePayload, DeviceStream } from '@/types/device'

export const getDevices = () => request.get<unknown, { data: Device[] }>('/devices')
export const getDevice = (id: number) => request.get<unknown, { data: Device }>(`/devices/${id}`)
export const getDeviceStreams = (id: number) => request.get<unknown, { data: DeviceStream[] }>(`/devices/${id}/streams`)
export const createDevice = (payload: DevicePayload) => request.post('/admin/devices', payload)
export const updateDevice = (id: number, payload: DevicePayload) => request.put(`/admin/devices/${id}`, payload)
export const deleteDevice = (id: number) => request.delete(`/admin/devices/${id}`)
export const batchDeleteDevices = (ids: number[]) => request.post('/admin/devices/batch-delete', { ids })
export const previewDeviceImport = (file: File) => {
  const form = new FormData()
  form.append('file', file)
  return request.post('/admin/devices/import/preview', form)
}
export const confirmDeviceImport = (preview_token: string, duplicate_strategy: string) =>
  request.post('/admin/devices/import/confirm', { preview_token, duplicate_strategy })

