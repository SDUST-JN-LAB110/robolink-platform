<template>
  <a-modal :open="open" :title="device?.id ? '修改设备' : '添加设备'" width="980px" @ok="submit" @cancel="$emit('update:open', false)" destroy-on-close>
    <div class="device-form-layout">
      <a-form class="device-form-fields" layout="vertical" :model="form">
        <a-form-item label="设备名称" required><a-input v-model:value="form.device_name" /></a-form-item>
        <a-form-item label="设备 IP" required><a-input v-model:value="form.device_ip" /></a-form-item>
        <a-form-item label="设备类型" required>
          <a-radio-group v-model:value="form.device_type">
            <a-radio-button value="DOG">机械狗</a-radio-button>
            <a-radio-button value="DRONE">无人机</a-radio-button>
            <a-radio-button value="HUMANOID">人形机器人</a-radio-button>
            <a-radio-button value="AUTO_CAR">无人车</a-radio-button>
          </a-radio-group>
        </a-form-item>
      </a-form>
      <div class="device-preview-panel">
        <div class="device-preview-label">{{ deviceTypeLabel(form.device_type) }}</div>
        <DeviceImage class="device-preview-image" :type="form.device_type" />
      </div>
    </div>
    <PageToolbar><a-button type="primary" @click="addStream">添加视频流</a-button></PageToolbar>
    <a-table :data-source="form.streams" :columns="columns" size="small" :pagination="false" row-key="stream_type" :scroll="{ y: 220 }">
      <template #bodyCell="{ column, record, index }">
        <template v-if="column.key === 'action'"><a-space><a @click="editStream(record, index)">修改</a><a @click="removeStream(index)">删除</a></a-space></template>
      </template>
    </a-table>
    <DeviceStreamFormModal v-model:open="streamOpen" :value="editingStream" @submit="saveStream" />
  </a-modal>
</template>
<script setup lang="ts">
import { reactive, ref, watch } from 'vue'
import DeviceImage from '@/components/common/DeviceImage.vue'
import PageToolbar from '@/components/common/PageToolbar.vue'
import DeviceStreamFormModal from './DeviceStreamFormModal.vue'
import type { Device, DevicePayload, DeviceStreamPayload } from '@/types/device'
import { deviceTypeLabel } from '@/utils/deviceType'
import { streamTypeLabel } from '@/utils/stream'

const props = defineProps<{ open: boolean; device?: Device | null }>()
const emit = defineEmits<{ 'update:open': [value: boolean]; submit: [value: DevicePayload] }>()
const form = reactive<DevicePayload>({ device_name: '', device_type: 'DOG', device_ip: '', streams: [] })
const streamOpen = ref(false)
const editingIndex = ref(-1)
const editingStream = ref<DeviceStreamPayload | null>(null)
const columns = [
  { title: '视频流类型', dataIndex: 'stream_type', customRender: ({ text }: any) => streamTypeLabel(text) },
  { title: '协议', dataIndex: 'protocol' },
  { title: '视频流 URL', dataIndex: 'url_template', ellipsis: true },
  { title: '账号状态', dataIndex: 'username_status', customRender: ({ record }: any) => record.username ? '已设置' : '未设置' },
  { title: '密码状态', dataIndex: 'password_status', customRender: ({ record }: any) => record.has_password || record.password ? '已设置' : '未设置' },
  { title: '操作', key: 'action', fixed: 'right' },
]
watch(() => props.device, (device) => {
  Object.assign(form, device ? {
    device_name: device.device_name,
    device_type: device.device_type,
    device_ip: device.device_ip,
    streams: (device.streams || []).map((s) => ({ id: s.id, stream_type: s.stream_type, protocol: s.protocol, url_template: s.url_template, username: null, password: null, clear_password: false })),
  } : { device_name: '', device_type: 'DOG', device_ip: '', streams: [] })
}, { immediate: true })
function addStream() { editingIndex.value = -1; editingStream.value = null; streamOpen.value = true }
function editStream(record: DeviceStreamPayload, index: number) { editingIndex.value = index; editingStream.value = { ...record }; streamOpen.value = true }
function saveStream(value: DeviceStreamPayload) { editingIndex.value >= 0 ? form.streams.splice(editingIndex.value, 1, value) : form.streams.push(value) }
function removeStream(index: number) { form.streams.splice(index, 1) }
function submit() { emit('submit', JSON.parse(JSON.stringify(form))); emit('update:open', false) }
</script>
<style scoped>
.device-form-layout {
  display: grid;
  grid-template-columns: minmax(0, 1fr) 320px;
  gap: 24px;
  align-items: stretch;
  margin-bottom: 16px;
}

.device-form-fields {
  min-width: 0;
}

.device-preview-panel {
  position: relative;
  display: grid;
  place-items: center;
  min-height: 238px;
  padding: 28px 24px;
  overflow: hidden;
  border: 1px solid #d9eaff;
  border-radius: 12px;
  background:
    linear-gradient(90deg, rgba(22, 119, 255, .05) 1px, transparent 1px),
    linear-gradient(0deg, rgba(22, 119, 255, .05) 1px, transparent 1px),
    linear-gradient(135deg, #fbfdff 0%, #eef7ff 100%);
  background-size: 28px 28px, 28px 28px, auto;
}

.device-preview-label {
  position: absolute;
  top: 14px;
  left: 16px;
  color: #1677ff;
  font-size: 14px;
  font-weight: 600;
}

.device-preview-image {
  --device-image-width: 100%;
  --device-image-height: 190px;
  max-width: 286px;
}

@media (max-width: 900px) {
  .device-form-layout {
    grid-template-columns: 1fr;
  }

  .device-preview-panel {
    min-height: 180px;
  }

  .device-preview-image {
    --device-image-height: 140px;
  }
}
</style>
