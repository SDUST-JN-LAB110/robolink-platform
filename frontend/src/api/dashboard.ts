import request from './request'

export const getDashboardSummary = () => request.get('/dashboard/summary')
export const getDeviceStatus = (device_id: number) => request.get('/dashboard/device-status', { params: { device_id } })

