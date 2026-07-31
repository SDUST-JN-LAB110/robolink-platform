<template>
  <a-layout class="page-fill admin-layout">
    <a-layout-sider class="admin-sider" theme="light" width="224">
      <div class="admin-brand">
        <div class="admin-brand-main">异构智能无人协同平台</div>
        <div class="admin-brand-sub">协同平台管理</div>
      </div>
      <a-menu mode="inline" :selected-keys="[route.path]" @click="onMenu">
        <a-menu-item key="/admin/devices"><DatabaseOutlined />设备管理</a-menu-item>
        <a-menu-item key="/admin/monitor-channels"><VideoCameraOutlined />监控通道管理</a-menu-item>
        <a-menu-item key="/dashboard"><RollbackOutlined />返回用户中控台</a-menu-item>
      </a-menu>
    </a-layout-sider>
    <a-layout>
      <a-layout-header class="admin-header">
        <strong>{{ title }}</strong>
        <span class="time"><ClockCircleOutlined />{{ now }}</span>
        <a-dropdown>
          <span class="user-chip"><a-avatar class="avatar" :icon="h(UserOutlined)" /> <span>{{ auth.username }}</span><DownOutlined /></span>
          <template #overlay>
            <a-menu>
              <a-menu-item @click="router.push('/dashboard')">返回用户中控台</a-menu-item>
              <a-menu-item @click="logout">退出登录</a-menu-item>
            </a-menu>
          </template>
        </a-dropdown>
      </a-layout-header>
      <a-layout-content class="admin-content"><router-view /></a-layout-content>
    </a-layout>
  </a-layout>
</template>

<script setup lang="ts">
import { computed, h, onBeforeUnmount, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ClockCircleOutlined, DatabaseOutlined, DownOutlined, RollbackOutlined, UserOutlined, VideoCameraOutlined } from '@ant-design/icons-vue'
import dayjs from 'dayjs'
import { useAuthStore } from '@/stores/auth'

const auth = useAuthStore()
const route = useRoute()
const router = useRouter()
const title = computed(() => route.path.includes('monitor') ? '监控通道管理' : '设备管理')
const now = ref(dayjs().format('YYYY-MM-DD HH:mm:ss'))
const timer = window.setInterval(() => (now.value = dayjs().format('YYYY-MM-DD HH:mm:ss')), 1000)
onBeforeUnmount(() => window.clearInterval(timer))
function onMenu({ key }: { key: string }) { router.push(key) }
function logout() { auth.logout(); router.replace('/login') }
</script>

<style scoped>
.admin-layout { background: linear-gradient(180deg, #f7fbff 0%, #eef4fb 100%); }
.admin-sider {
  background: rgba(248, 251, 255, .88) !important;
  border-right: 1px solid rgba(25, 80, 140, .08);
  box-shadow: 1px 0 0 rgba(255,255,255,.9);
  backdrop-filter: blur(10px);
}
.admin-brand {
  height: 76px;
  display: flex;
  flex-direction: column;
  justify-content: center;
  padding: 0 18px;
  border-bottom: 1px solid rgba(25, 80, 140, .08);
}
.admin-brand-main {
  color: #111827;
  font-size: 15px;
  line-height: 1.2;
  font-weight: 750;
}
.admin-brand-sub {
  margin-top: 7px;
  color: #6b7a90;
  font-size: 12px;
  line-height: 1;
}
.admin-sider :deep(.ant-menu) {
  padding: 12px 10px;
  background: transparent;
  border-inline-end: 0 !important;
}
.admin-sider :deep(.ant-menu-item) {
  height: 42px;
  display: flex;
  align-items: center;
  gap: 16px;
  margin: 4px 0;
  padding-left: 24px !important;
  border-radius: 8px;
  color: #344054;
  font-weight: 600;
}
.admin-sider :deep(.ant-menu-title-content) {
  margin-inline-start: 0 !important;
  line-height: 1;
}
.admin-sider :deep(.ant-menu-item .anticon) {
  flex: 0 0 18px;
  width: 18px;
  min-width: 18px;
  margin-inline-end: 0 !important;
  color: #667085;
  font-size: 16px;
}
.admin-sider :deep(.ant-menu-item-selected) {
  color: #1677ff;
  background: linear-gradient(135deg, rgba(22,119,255,.14), rgba(22,119,255,.06));
  box-shadow: inset 0 0 0 1px rgba(22,119,255,.10);
}
.admin-sider :deep(.ant-menu-item-selected .anticon) { color: #1677ff; }
.admin-header {
  height: 64px;
  padding: 0 30px;
  display: grid;
  grid-template-columns: 1fr auto auto;
  gap: 28px;
  align-items: center;
  background: rgba(248,251,255,.9);
  border-bottom: 1px solid rgba(25, 80, 140, .08);
  box-shadow: 0 1px 0 rgba(255,255,255,.86);
  backdrop-filter: blur(10px);
}
.admin-header strong {
  color: #111827;
  font-size: 18px;
  font-weight: 750;
}
.time {
  display: inline-flex;
  gap: 8px;
  align-items: center;
  color: #344054;
  font-size: 14px;
}
.time :deep(.anticon) { color: #8a9ab0; font-size: 17px; }
.admin-content {
  height: calc(100vh - 64px);
  overflow: hidden;
  padding: 14px 18px 18px;
  background: transparent;
}
.user-chip {
  height: 34px;
  display: inline-flex;
  gap: 8px;
  align-items: center;
  color: #111827;
  font-weight: 600;
  cursor: pointer;
}
.avatar { width: 32px; height: 32px; background: #1677ff; box-shadow: 0 6px 14px rgba(22,119,255,.18); }
</style>
