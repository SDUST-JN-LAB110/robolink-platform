<template>
  <div class="status-bar">
    <div class="status-cell"><span>运行状态</span><strong class="pill">正常</strong></div>
    <div class="status-cell"><span>电量</span><strong>{{ status?.battery || 0 }}%</strong><a-progress :percent="status?.battery || 0" :show-info="false" size="small" stroke-color="#12b76a" /></div>
    <div class="status-cell"><span>速度</span><strong>{{ status?.speed || 0 }} m/s</strong></div>
    <div class="status-cell"><span>温度</span><strong>{{ status?.temperature || 0 }} ℃</strong><AlertOutlined class="temperature" /></div>
    <div class="status-cell"><span>网络</span><strong class="network">{{ status?.network_quality || '-' }}</strong><SignalFilled class="signal" /></div>
  </div>
</template>
<script setup lang="ts">
import { AlertOutlined, SignalFilled } from '@ant-design/icons-vue'
defineProps<{ status: Record<string, any> | null }>()
</script>
<style scoped>
.status-bar {
  height: 74px;
  display: grid;
  grid-template-columns: 1fr 1.35fr 1.25fr 1.25fr 1.25fr;
  gap: 0;
  padding: 8px;
  background: #fff;
  border: 1px solid #e8eef7;
  border-radius: 10px;
  box-shadow: var(--dashboard-card-shadow);
}
.status-cell {
  min-width: 0;
  display: grid;
  align-content: center;
  gap: 4px;
  padding: 0 18px;
  border-right: 1px solid #e8eef7;
  color: #344054;
  font-size: 13px;
}
.status-cell:last-child { border-right: 0; }
.status-cell strong { font-size: 18px; line-height: 1; color: #111827; }
.pill { width: fit-content; padding: 5px 14px; border-radius: 999px; color: #12b76a !important; background: #dcfae6; font-size: 14px !important; }
.temperature { color: #f04438; font-size: 24px; justify-self: end; margin-top: -26px; }
.network { color: #079455 !important; }
.signal { color: #12b76a; font-size: 28px; justify-self: end; margin-top: -28px; }
</style>
