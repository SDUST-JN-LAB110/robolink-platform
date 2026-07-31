<template>
  <div class="alert-task-stack">
    <a-card class="panel-card alert-card" size="small">
      <template #title>告警事件流</template>
      <template #extra><a-button type="link" size="small" @click="showAllAlerts">全部 <RightOutlined /></a-button></template>
      <div ref="alertListRef" class="scroll-list">
        <div v-for="item in displayedAlerts" :key="item.id" class="alert-item" :class="item.severity.toLowerCase()">
          <div class="severity-icon"><FireOutlined v-if="item.severity === 'HIGH'" /><WarningOutlined v-else-if="item.severity === 'MEDIUM'" /><RadarChartOutlined v-else /></div>
          <a-tag class="severity-tag" :color="severityColor(item.severity)">{{ severityText(item.severity) }}</a-tag>
          <div class="item-body">
            <strong>{{ item.event_name }}</strong>
            <span>发生时间：{{ formatTime(item.occurred_at) }}</span>
            <span>上报设备：{{ item.reporting_device_name || '未处置' }}</span>
            <span>地点：{{ item.location_text || '未处置' }}</span>
          </div>
        </div>
      </div>
    </a-card>
    <a-card class="panel-card task-card" size="small">
      <template #title>任务分配</template>
      <template #extra><a-button type="link" size="small">全部 <RightOutlined /></a-button></template>
      <div ref="taskListRef" class="task-list">
        <div v-for="item in displayedAssignments" :key="item.event_id" class="task-item">
          <a-tag class="task-level" :color="taskColor(item.assignment_status)">{{ taskText(item.assignment_status) }}</a-tag>
          <div>
            <strong>{{ item.event_name }}</strong>
            <span>设备：{{ item.assigned_device_name || '未处置' }}</span>
            <span>类型：{{ item.assigned_device_type || '未处置' }}</span>
            <span>处置时间：{{ formatTime(item.processed_at || item.assigned_at) }}</span>
          </div>
        </div>
      </div>
    </a-card>
    <a-modal v-model:open="modalOpen" title="全部告警事件" width="900px" :footer="null">
      <a-table :data-source="allAlerts" :columns="columns" :pagination="{ pageSize: 8 }" :scroll="{ y: 420 }" row-key="id" size="small" />
    </a-modal>
  </div>
</template>
<script setup lang="ts">
import { computed, nextTick, ref, watch } from 'vue'
import { FireOutlined, RadarChartOutlined, RightOutlined, WarningOutlined } from '@ant-design/icons-vue'
import { getAlerts } from '@/api/alerts'
import { formatTime } from '@/utils/date'
import type { AlertEvent, AssignmentState, Severity } from '@/types/alert'

const props = defineProps<{ alerts: AlertEvent[]; assignments: AssignmentState[] }>()
const modalOpen = ref(false)
const allAlerts = ref<AlertEvent[]>([])
const alertListRef = ref<HTMLElement>()
const taskListRef = ref<HTMLElement>()
const displayedAlerts = computed(() => props.alerts.slice(0, 10).reverse())
const displayedAssignments = computed(() => props.assignments.slice(0, 10).reverse())
const columns = [
  { title: '风险等级', dataIndex: 'severity' },
  { title: '事件名称', dataIndex: 'event_name' },
  { title: '发生时间', dataIndex: 'occurred_at', customRender: ({ text }: { text: string }) => formatTime(text) },
  { title: '上报设备', dataIndex: 'reporting_device_name' },
  { title: '地点', dataIndex: 'location_text' },
]
function severityColor(value: Severity) { return value === 'HIGH' ? 'red' : value === 'MEDIUM' ? 'orange' : 'blue' }
function severityText(value: Severity) { return value === 'HIGH' ? '高危' : value === 'MEDIUM' ? '中危' : '低危' }
function taskColor(value: string) { return value === 'ASSIGNED' ? 'red' : value === 'PROCESSING' ? 'orange' : 'blue' }
function taskText(value: string) { return value === 'ASSIGNED' ? '高' : value === 'PROCESSING' ? '中' : '低' }
async function showAllAlerts() {
  const res = await getAlerts({ all: true, page_size: 100 })
  allAlerts.value = res.data.items
  modalOpen.value = true
}
function scrollToBottom(el?: HTMLElement) {
  if (!el) return
  el.scrollTop = el.scrollHeight
}
watch(
  () => [props.alerts.map((item) => item.id).join(','), props.assignments.map((item) => `${item.event_id}:${item.assignment_status}:${item.assigned_at || ''}:${item.processed_at || ''}`).join(',')],
  async () => {
    await nextTick()
    scrollToBottom(alertListRef.value)
    scrollToBottom(taskListRef.value)
  },
  { immediate: true },
)
</script>
<style scoped>
.alert-task-stack { height: 100%; display: grid; grid-template-rows: minmax(0, 1fr) minmax(0, 1.05fr); gap: 12px; overflow: hidden; }
.panel-card {
  min-height: 0;
  border: 1px solid #e8eef7;
  border-radius: 10px;
  box-shadow: var(--dashboard-card-shadow);
  overflow: hidden;
}
.panel-card :deep(.ant-card-head) { min-height: 42px; padding: 0 16px; border-bottom: 0; }
.panel-card :deep(.ant-card-head-title) { padding: 10px 0 4px; font-size: 16px; font-weight: 700; }
.panel-card :deep(.ant-card-extra) { padding: 8px 0 0; }
.panel-card :deep(.ant-card-body) { height: calc(100% - 42px); padding: 0 12px 12px; overflow: hidden; }
.scroll-list,
.task-list { height: 100%; overflow: auto; padding-right: 4px; }
.alert-item {
  position: relative;
  display: grid;
  grid-template-columns: 48px minmax(0, 1fr);
  gap: 10px;
  min-height: 95px;
  margin-bottom: 9px;
  padding: 13px 12px;
  border: 1px solid #e8eef7;
  border-radius: 8px;
  background: #fff;
}
.alert-item.high { border-color: #ffd6d3; background: #fff8f6; }
.alert-item.medium { border-color: #ffdfb5; background: #fffaf3; }
.alert-item.low { border-color: #cfe4ff; background: #f6fbff; }
.severity-icon { grid-row: 1 / span 2; align-self: center; display: grid; place-items: center; font-size: 28px; }
.high .severity-icon { color: #f04438; }
.medium .severity-icon { color: #fa8c16; }
.low .severity-icon { color: #1677ff; }
.severity-tag { position: absolute; top: 12px; left: 14px; margin: 0; font-weight: 700; }
.item-body { grid-column: 2; display: grid; gap: 2px; color: #344054; font-size: 12px; }
.item-body strong,
.task-item strong { color: #202939; font-size: 14px; margin-bottom: 2px; }
.task-item {
  display: grid;
  grid-template-columns: 38px minmax(0, 1fr);
  gap: 10px;
  margin-bottom: 8px;
  padding: 10px 12px;
  border: 1px solid #e8eef7;
  border-radius: 8px;
  background: #fff;
}
.task-level { height: 24px; margin: 2px 0 0; display: inline-flex; justify-content: center; align-items: center; font-weight: 800; }
.task-item div { display: grid; grid-template-columns: 1fr 1fr; gap: 2px 10px; color: #344054; font-size: 12px; }
.task-item strong { grid-column: 1 / 3; }
</style>
