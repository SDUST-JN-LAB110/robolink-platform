import { defineStore } from 'pinia'
import { getDeviceStreams, getDevices } from '@/api/devices'
import type { Device, DeviceStream } from '@/types/device'

export const useDeviceStore = defineStore('device', {
  state: () => ({ devices: [] as Device[], current: null as Device | null, streams: [] as DeviceStream[] }),
  actions: {
    async loadDevices() {
      const res = await getDevices()
      this.devices = res.data
      if (!this.current && this.devices.length) await this.selectDevice(this.devices[0])
    },
    async selectDevice(device: Device) {
      this.current = device
      const res = await getDeviceStreams(device.id)
      this.streams = res.data
    },
  },
})

