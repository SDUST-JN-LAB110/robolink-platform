<template>
  <a-modal :open="open" title="设备详情" width="820px" @cancel="$emit('update:open', false)" destroy-on-close>
    <template #footer><a-button @click="$emit('edit')">修改</a-button></template>
    <a-descriptions bordered size="small" :column="2" v-if="device">
      <a-descriptions-item label="设备 ID">{{ device.id }}</a-descriptions-item>
      <a-descriptions-item label="设备名称">{{ device.device_name }}</a-descriptions-item>
      <a-descriptions-item label="设备类型">{{ deviceTypeLabel(device.device_type) }}</a-descriptions-item>
      <a-descriptions-item label="设备 IP">{{ device.device_ip }}</a-descriptions-item>
      <a-descriptions-item label="创建时间">{{ formatTime(device.created_at) }}</a-descriptions-item>
      <a-descriptions-item label="修改时间">{{ formatTime(device.updated_at) }}</a-descriptions-item>
    </a-descriptions>
    <a-table style="margin-top:12px" :data-source="device?.streams || []" :columns="columns" row-key="id" size="small" :pagination="false" />
  </a-modal>
</template>
<script setup lang="ts">
import { deviceTypeLabel } from '@/utils/deviceType'
import { formatTime } from '@/utils/date'
import { streamTypeLabel } from '@/utils/stream'
import type { Device } from '@/types/device'
defineProps<{ open: boolean; device?: Device | null }>()
defineEmits<{ 'update:open': [value: boolean]; edit: [] }>()
const columns = [
  { title: '类型', dataIndex: 'stream_type', customRender: ({ text }: any) => streamTypeLabel(text) },
  { title: '协议', dataIndex: 'protocol' },
  { title: 'URL', dataIndex: 'url_template', ellipsis: true },
  { title: '账号', dataIndex: 'username_status' },
  { title: '密码', dataIndex: 'password_status' },
]
</script>

