<template>
  <div class="stat-grid">
    <a-card class="stat-card danger">
      <div class="stat-content">
        <strong>预警次数</strong>
        <div class="stat-value">{{ summary.alert_count }}</div>
      </div>
      <span class="icon-wrap"><ThunderboltOutlined /></span>
    </a-card>
    <a-card class="stat-card primary">
      <div class="stat-content">
        <strong>视频通道数量</strong>
        <div class="stat-value">{{ summary.video_channel_count }}</div>
      </div>
      <span class="icon-wrap"><VideoCameraOutlined /></span>
    </a-card>
    <a-card class="stat-card success">
      <div class="stat-content">
        <strong>设备上线数目</strong>
        <div class="stat-value">{{ summary.online_device_count }}</div>
      </div>
      <span class="icon-wrap"><ApiOutlined /></span>
    </a-card>
  </div>
</template>
<script setup lang="ts">
import { ApiOutlined, ThunderboltOutlined, VideoCameraOutlined } from '@ant-design/icons-vue'

defineProps<{ summary: { alert_count: number; video_channel_count: number; online_device_count: number } }>()
</script>
<style scoped>
.stat-grid { min-width: 0; display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 12px; }
.stat-card {
  height: 100%;
  border: 1px solid #e8eef7;
  border-radius: 10px;
  box-shadow: var(--dashboard-card-shadow);
  overflow: hidden;
}
.stat-card :deep(.ant-card-body) {
  height: 100%;
  position: relative;
  padding: 22px 18px;
}
.icon-wrap {
  position: absolute;
  bottom: 20px;
  right: 18px;
  width: 48px;
  height: 48px;
  display: grid;
  place-items: center;
  border-radius: 12px;
  color: #fff;
  font-size: 24px;
  box-shadow: 0 8px 18px rgba(22,119,255,.22);
}
.stat-content {
  min-width: 0;
  padding-right: 8px;
  display: grid;
  gap: 14px;
  align-content: start;
}
.stat-content strong { white-space: nowrap; color: #202939; font-size: 16px; font-weight: 800; }
.stat-value { font-size: 40px; line-height: 1; font-weight: 800; letter-spacing: 0; }
.danger { background: linear-gradient(135deg, #fff 0%, #fff3f0 100%); }
.primary { background: linear-gradient(135deg, #fff 0%, #eef6ff 100%); }
.success { background: linear-gradient(135deg, #fff 0%, #ecfdf3 100%); }
.danger .icon-wrap { background: #ff4d4f; box-shadow: 0 10px 22px rgba(240,68,56,.22); }
.danger .stat-value { color: #f04438; }
.primary .icon-wrap { background: #1677ff; box-shadow: 0 10px 22px rgba(22,119,255,.22); }
.primary .stat-value { color: #1677ff; }
.success .icon-wrap { background: #12b76a; box-shadow: 0 10px 22px rgba(18,183,106,.22); }
.success .stat-value { color: #12b76a; }
</style>
