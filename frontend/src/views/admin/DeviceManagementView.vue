<template>
  <div class="admin-page">
    <PageToolbar>
      <a-button type="primary" @click="openCreate"><PlusOutlined />添加设备</a-button>
      <a-button danger :disabled="!selectedRowKeys.length" @click="batchRemove"><DeleteOutlined />批量删除设备</a-button>
      <a-button @click="importOpen = true"><UploadOutlined />批量导入设备</a-button>
      <a-button @click="download('/admin/devices/export', 'devices.xlsx')"><DownloadOutlined />导出全部设备</a-button>
    </PageToolbar>
    <div class="table-shell">
      <a-table :data-source="devices" :columns="columns" row-key="id" :row-selection="rowSelection" :scroll="{ y: tableHeight, x: 980 }" :pagination="{ pageSize: 12 }" size="small">
        <template #bodyCell="{ column, record }">
          <template v-if="column.key === 'device_type'">{{ deviceTypeLabel(record.device_type) }}</template>
          <template v-if="column.key === 'created_at'">{{ formatTime(record.created_at) }}</template>
          <template v-if="column.key === 'action'">
            <a-space><a @click="showDetail(record)">查看</a><a @click="openEdit(record)">修改</a><a-popconfirm title="确认删除该设备？" @confirm="remove(record.id)"><a>删除</a></a-popconfirm></a-space>
          </template>
        </template>
      </a-table>
    </div>
    <DeviceFormModal v-model:open="formOpen" :device="editing" @submit="save" />
    <DeviceDetailModal v-model:open="detailOpen" :device="detail" @edit="detailToEdit" />
    <ImportPreviewModal v-model:open="importOpen" :preview-api="previewDeviceImport" :confirm-api="confirmDeviceImport" @done="load" />
  </div>
</template>
<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { DeleteOutlined, DownloadOutlined, PlusOutlined, UploadOutlined } from '@ant-design/icons-vue'
import { batchDeleteDevices, createDevice, deleteDevice, getDevice, getDevices, previewDeviceImport, confirmDeviceImport, updateDevice } from '@/api/devices'
import { download } from '@/api/request'
import DeviceDetailModal from '@/components/admin/DeviceDetailModal.vue'
import DeviceFormModal from '@/components/admin/DeviceFormModal.vue'
import ImportPreviewModal from '@/components/admin/ImportPreviewModal.vue'
import PageToolbar from '@/components/common/PageToolbar.vue'
import { useTableHeight } from '@/composables/useTableHeight'
import { deviceTypeLabel } from '@/utils/deviceType'
import { formatTime } from '@/utils/date'
import type { Device, DevicePayload } from '@/types/device'

const devices = ref<Device[]>([])
const selectedRowKeys = ref<number[]>([])
const formOpen = ref(false)
const detailOpen = ref(false)
const importOpen = ref(false)
const editing = ref<Device | null>(null)
const detail = ref<Device | null>(null)
const tableHeight = useTableHeight(250)
const rowSelection = computed(() => ({ selectedRowKeys: selectedRowKeys.value, onChange: (keys: number[]) => { selectedRowKeys.value = keys } }))
const columns = [
  { title: '设备名称', dataIndex: 'device_name', filters: [], filterSearch: true, onFilter: (v:any, r:Device) => r.device_name.includes(v) },
  { title: '设备类型', key: 'device_type', dataIndex: 'device_type', filters: ['DOG','DRONE','HUMANOID','AUTO_CAR'].map((v) => ({ text: deviceTypeLabel(v), value: v })), onFilter: (v:any, r:Device) => r.device_type === v },
  { title: '设备 ID', dataIndex: 'id', sorter: (a:Device,b:Device)=>a.id-b.id },
  { title: '设备 IP', dataIndex: 'device_ip' },
  { title: '视频流数量', dataIndex: 'stream_count', sorter: (a:Device,b:Device)=>a.stream_count-b.stream_count },
  { title: '创建时间', key: 'created_at', dataIndex: 'created_at', sorter: true },
  { title: '操作', key: 'action', fixed: 'right', width: 160 },
]
async function load() { devices.value = (await getDevices()).data }
function openCreate() { editing.value = null; formOpen.value = true }
async function openEdit(row: Device) { editing.value = (await getDevice(row.id)).data; formOpen.value = true }
async function showDetail(row: Device) { detail.value = (await getDevice(row.id)).data; detailOpen.value = true }
function detailToEdit() { editing.value = detail.value; detailOpen.value = false; formOpen.value = true }
async function save(payload: DevicePayload) { editing.value?.id ? await updateDevice(editing.value.id, payload) : await createDevice(payload); await load() }
async function remove(id: number) { await deleteDevice(id); await load() }
async function batchRemove() { await batchDeleteDevices(selectedRowKeys.value); selectedRowKeys.value = []; await load() }
onMounted(load)
</script>
<style scoped>
.admin-page { height: 100%; overflow: hidden; }
</style>
