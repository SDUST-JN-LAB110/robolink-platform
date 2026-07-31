<template>
  <a-modal :open="open" title="Excel 批量导入" width="900px" @cancel="$emit('update:open', false)" destroy-on-close>
    <template #footer>
      <a-space>
        <a-button @click="$emit('update:open', false)">取消</a-button>
        <a-button type="primary" :disabled="!previewToken" @click="confirm('overwrite')">覆盖</a-button>
        <a-button :disabled="!previewToken" @click="confirm('skip')">跳过</a-button>
      </a-space>
    </template>
    <a-space>
      <a-upload :before-upload="beforeUpload" :show-upload-list="false" accept=".xlsx"><a-button>选择文件</a-button></a-upload>
      <a-button type="primary" :disabled="!file" @click="preview">开始导入</a-button>
    </a-space>
    <a-alert v-if="duplicateCount" style="margin: 12px 0" type="warning" :message="`检测到 ${duplicateCount} 条重复数据，请选择处理方式。`" show-icon />
    <a-table style="margin-top:12px" :data-source="items" :columns="columns" row-key="row" size="small" :pagination="false" :scroll="{ y: 420 }" />
  </a-modal>
</template>
<script setup lang="ts">
import { ref } from 'vue'
const props = defineProps<{ open: boolean; previewApi: (file: File) => Promise<any>; confirmApi: (token: string, strategy: string) => Promise<any> }>()
const emit = defineEmits<{ 'update:open': [value: boolean]; done: [] }>()
const file = ref<File | null>(null)
const items = ref<any[]>([])
const previewToken = ref('')
const duplicateCount = ref(0)
const columns = [
  { title: '行号', dataIndex: 'row', width: 70 },
  { title: '名称', dataIndex: 'monitor_name' },
  { title: 'URL/IP', dataIndex: 'webrtc_url', customRender: ({ record }: any) => record.webrtc_url || record.device_ip },
  { title: '重复', dataIndex: 'duplicate', customRender: ({ text }: any) => text ? '是' : '否' },
  { title: '错误', dataIndex: 'errors', customRender: ({ text }: any) => (text || []).join('；') },
]
function beforeUpload(selected: File) { file.value = selected; return false }
async function preview() {
  if (!file.value) return
  const res = await props.previewApi(file.value)
  previewToken.value = res.data.preview_token
  items.value = res.data.items
  duplicateCount.value = res.data.duplicate_count
}
async function confirm(strategy: string) {
  await props.confirmApi(previewToken.value, strategy)
  emit('done')
  emit('update:open', false)
}
</script>

