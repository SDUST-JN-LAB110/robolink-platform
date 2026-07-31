import request from './request'
import type { DeviceLocation } from '@/types/location'

export const getLocations = (device_id = -1) =>
  request.get<unknown, { data: DeviceLocation[] }>('/location_get', { params: { device_id } })

