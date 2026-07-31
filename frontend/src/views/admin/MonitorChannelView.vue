<template>
  <div class="admin-page">
    <PageToolbar>
      <a-button @click="importOpen = true"><UploadOutlined />Excel 批量导入</a-button>
      <a-button danger :disabled="!selectedRowKeys.length" @click="passwordOpen = true"><DeleteOutlined />批量删除</a-button>
      <a-button @click="download('/admin/monitor-channels/export', 'monitor_channels.xlsx')"><DownloadOutlined />全部导出到 Excel</a-button>
      <a-button type="primary" @click="openCreate"><PlusOutlined />添加监控通道</a-button>
    </PageToolbar>
    <div class="table-shell">
      <a-table :data-source="channels" :columns="columns" row-key="id" :row-selection="rowSelection" :scroll="{ y: tableHeight, x: 1120 }" :pagination="{ pageSize: 12 }" size="small">
        <template #bodyCell="{ column, record }">
          <template v-if="column.key === 'tags'"><a-tag v-for="tag in record.tags" :key="tag">{{ tag }}</a-tag></template>
          <template v-if="column.key === 'created_at'">{{ formatTime(record.created_at) }}</template>
          <template v-if="column.key === 'action'">
            <a-space><a @click="openEdit(record)">修改</a><a-popconfirm title="确认删除该监控通道？" @confirm="remove(record.id)"><a>删除</a></a-popconfirm></a-space>
          </template>
        </template>
      </a-table>
    </div>
    <MonitorChannelFormModal v-model:open="formOpen" :value="editing" @submit="save" />
    <PasswordConfirmModal v-model:open="passwordOpen" @submit="batchRemove" />
    <ImportPreviewModal v-model:open="importOpen" :preview-api="previewMonitorImport" :confirm-api="confirmMonitorImport" @done="load" />
  </div>
</template>
<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { DeleteOutlined, DownloadOutlined, PlusOutlined, UploadOutlined } from '@ant-design/icons-vue'
import { batchDeleteMonitorChannels, createMonitorChannel, deleteMonitorChannel, getMonitorChannels, previewMonitorImport, confirmMonitorImport, updateMonitorChannel } from '@/api/monitorChannels'
import { download } from '@/api/request'
import ImportPreviewModal from '@/components/admin/ImportPreviewModal.vue'
import MonitorChannelFormModal from '@/components/admin/MonitorChannelFormModal.vue'
import PasswordConfirmModal from '@/components/admin/PasswordConfirmModal.vue'
import PageToolbar from '@/components/common/PageToolbar.vue'
import { useTableHeight } from '@/composables/useTableHeight'
import { formatTime } from '@/utils/date'
import type { MonitorChannel } from '@/types/monitor'

const channels = ref<MonitorChannel[]>([])
const selectedRowKeys = ref<number[]>([])
const formOpen = ref(false)
const passwordOpen = ref(false)
const importOpen = ref(false)
const editing = ref<MonitorChannel | null>(null)
const tableHeight = useTableHeight(250)
const rowSelection = computed(() => ({ selectedRowKeys: selectedRowKeys.value, onChange: (keys: number[]) => { selectedRowKeys.value = keys } }))
const columns = [
  { title: 'WebRTC URL', dataIndex: 'webrtc_url', filters: [], filterSearch: true, onFilter: (v:any, r:MonitorChannel) => r.webrtc_url.includes(v), ellipsis: true },
  { title: '监控名称', dataIndex: 'monitor_name', filters: [], filterSearch: true, onFilter: (v:any, r:MonitorChannel) => r.monitor_name.includes(v) },
  { title: '标签', key: 'tags', dataIndex: 'tags', filterSearch: true },
  { title: '账号状态', dataIndex: 'username_status' },
  { title: '密码状态', dataIndex: 'password_status' },
  { title: '创建时间', key: 'created_at', dataIndex: 'created_at', sorter: true },
  { title: '操作', key: 'action', fixed: 'right', width: 130 },
]
async function load() { channels.value = (await getMonitorChannels()).data }
function openCreate() { editing.value = null; formOpen.value = true }
function openEdit(row: MonitorChannel) { editing.value = row; formOpen.value = true }
async function save(payload: any) { editing.value?.id ? await updateMonitorChannel(editing.value.id, payload) : await createMonitorChannel(payload); await load() }
async function remove(id: number) { await deleteMonitorChannel(id); await load() }
async function batchRemove(password: string) { await batchDeleteMonitorChannels(selectedRowKeys.value, password); selectedRowKeys.value = []; await load() }
onMounted(load)
</script>
<style scoped>
.admin-page { height: 100%; overflow: hidden; }
</style>
