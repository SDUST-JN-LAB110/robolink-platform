import { defineStore } from 'pinia'
import { getDashboardSummary } from '@/api/dashboard'

export const useDashboardStore = defineStore('dashboard', {
  state: () => ({ summary: { alert_count: 0, video_channel_count: 0, online_device_count: 0 } }),
  actions: {
    async loadSummary() {
      const res = await getDashboardSummary()
      this.summary = res.data as typeof this.summary
    },
  },
})

