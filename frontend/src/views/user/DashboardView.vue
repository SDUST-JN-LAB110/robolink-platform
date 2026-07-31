<template>
  <div class="dashboard-screen">
    <section class="top-main">
      <StatisticCards :summary="dashboard.summary" />
      <DeviceSwitcher :devices="deviceStore.devices" :current-id="deviceStore.current?.id" @select="deviceStore.selectDevice" />
    </section>
    <section class="left-panel">
      <AlertTaskPanel :alerts="alerts" :assignments="assignments" />
    </section>
    <section class="center-panel">
      <MainStreamPanel :streams="deviceStore.streams" />
      <DeviceStatusBar :status="status" />
    </section>
    <section class="right-panel">
      <LocationCanvas :locations="locations" />
      <MonitorGrid :channels="channels" />
    </section>
    <footer class="dashboard-footer">© 2025 <span>异构智能无人协同平台</span> v1.0.0</footer>
  </div>
</template>
<script setup lang="ts">
import { onMounted, ref, watch } from 'vue'
import { getAlerts, getAssignments } from '@/api/alerts'
import { getDeviceStatus } from '@/api/dashboard'
import { getLocations } from '@/api/locations'
import { getMonitorChannels } from '@/api/monitorChannels'
import AlertTaskPanel from '@/components/dashboard/AlertTaskPanel.vue'
import DeviceStatusBar from '@/components/dashboard/DeviceStatusBar.vue'
import DeviceSwitcher from '@/components/dashboard/DeviceSwitcher.vue'
import LocationCanvas from '@/components/dashboard/LocationCanvas.vue'
import MainStreamPanel from '@/components/dashboard/MainStreamPanel.vue'
import MonitorGrid from '@/components/dashboard/MonitorGrid.vue'
import StatisticCards from '@/components/dashboard/StatisticCards.vue'
import { POLLING_INTERVALS } from '@/config/polling'
import { usePolling } from '@/composables/usePolling'
import { useDashboardStore } from '@/stores/dashboard'
import { useDeviceStore } from '@/stores/device'
import type { AlertEvent, AssignmentState } from '@/types/alert'
import type { DeviceLocation } from '@/types/location'
import type { MonitorChannel } from '@/types/monitor'

const dashboard = useDashboardStore()
const deviceStore = useDeviceStore()
const alerts = ref<AlertEvent[]>([])
const assignments = ref<AssignmentState[]>([])
const locations = ref<DeviceLocation[]>([])
const channels = ref<MonitorChannel[]>([])
const status = ref<Record<string, any> | null>(null)

async function loadAlerts() { alerts.value = (await getAlerts({ limit: 10, all: false })).data.items }
async function loadAssignments() { assignments.value = (await getAssignments({ limit: 10, all: false })).data.items }
async function loadLocations() { locations.value = (await getLocations(-1)).data }
async function loadStatus() { if (deviceStore.current) status.value = (await getDeviceStatus(deviceStore.current.id)).data as any }
usePolling(loadAlerts, POLLING_INTERVALS.alerts).start()
usePolling(loadAssignments, POLLING_INTERVALS.assignments).start()
usePolling(loadLocations, POLLING_INTERVALS.locations).start()
usePolling(loadStatus, POLLING_INTERVALS.deviceStatus).start()
watch(() => deviceStore.current?.id, loadStatus)
onMounted(async () => {
  await Promise.all([dashboard.loadSummary(), deviceStore.loadDevices(), loadAlerts(), loadAssignments(), loadLocations()])
  channels.value = (await getMonitorChannels()).data
  await loadStatus()
})
</script>
<style scoped>
.dashboard-screen {
  height: 100%;
  display: grid;
  grid-template-columns: minmax(360px, 24%) minmax(620px, 47%) minmax(380px, 29%);
  grid-template-rows: 176px minmax(0, 1fr) 24px;
  gap: 12px;
  overflow: visible;
}
.top-main {
  grid-column: 1 / 3;
  display: grid;
  grid-template-columns: minmax(500px, 46%) minmax(520px, 54%);
  gap: 12px;
  min-width: 0;
  overflow: visible;
}
.left-panel,
.center-panel,
.right-panel {
  min-width: 0;
  min-height: 0;
  overflow: hidden;
}
.left-panel,
.center-panel,
.right-panel {
  display: flex;
  flex-direction: column;
  gap: 12px;
}
.right-panel {
  grid-column: 3;
  grid-row: 1 / 3;
}
.dashboard-footer {
  grid-column: 1 / 4;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 18px;
  color: #667085;
  font-size: 13px;
  line-height: 24px;
}
.dashboard-footer span {
  padding: 0 8px;
  background: transparent;
}
</style>
