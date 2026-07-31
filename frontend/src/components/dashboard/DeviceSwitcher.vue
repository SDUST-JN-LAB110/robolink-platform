<template>
  <a-card title="设备切换" class="soft-card switch-card" size="small">
    <div class="device-scroll">
      <button v-for="device in devices" :key="device.id" class="device-card" :class="{ active: currentId === device.id }" @click="$emit('select', device)">
        <DeviceImage :type="device.device_type" />
        <span class="device-text">
          <strong>{{ device.device_name }}</strong>
          <span><span class="online-dot" />在线</span>
        </span>
      </button>
    </div>
  </a-card>
</template>
<script setup lang="ts">
import DeviceImage from '@/components/common/DeviceImage.vue'
import type { Device } from '@/types/device'
defineProps<{ devices: Device[]; currentId?: number }>()
defineEmits<{ select: [device: Device] }>()
</script>
<style scoped>
.switch-card {
  height: 100%;
  border: 1px solid #e8eef7;
  border-radius: 10px;
  box-shadow: var(--dashboard-card-shadow);
  overflow: hidden;
}
.switch-card :deep(.ant-card-head) { min-height: 42px; padding: 0 18px; border-bottom: 0; }
.switch-card :deep(.ant-card-head-title) { padding: 12px 0 4px; font-size: 16px; font-weight: 800; }
.switch-card :deep(.ant-card-body) { height: calc(100% - 42px); padding: 10px 18px 16px; }
.device-scroll {
  display: grid;
  grid-auto-flow: column;
  grid-auto-columns: 238px;
  gap: 12px;
  height: 100%;
  overflow-x: auto;
  overflow-y: hidden;
  padding-bottom: 4px;
}
.device-scroll::-webkit-scrollbar { height: 6px; }
.device-scroll::-webkit-scrollbar-thumb { background: #cbd5e1; border-radius: 999px; }
.device-scroll::-webkit-scrollbar-track { background: transparent; }
.device-card {
  min-width: 0;
  height: 86px;
  border: 1px solid #dfe7f2;
  border-radius: 8px;
  background: rgba(255,255,255,.86);
  display: grid;
  grid-template-columns: 64px 1fr;
  align-items: center;
  gap: 10px;
  padding: 0 16px;
  cursor: pointer;
  color: #202939;
  transition: border-color .2s, box-shadow .2s, background .2s;
}
.device-card :deep(.device-image) { width: 58px; height: 46px; }
.device-card.active { border-color: #1677ff; box-shadow: inset 0 0 0 1px #1677ff; background: #f8fbff; }
.device-text { min-width: 0; display: grid; gap: 5px; text-align: left; }
.device-text strong { overflow: hidden; white-space: nowrap; text-overflow: ellipsis; font-size: 15px; }
.device-text span { color: #344054; font-size: 13px; }
.online-dot { width: 8px; height: 8px; display: inline-block; margin-right: 6px; border-radius: 50%; background: #12b76a; }
</style>
