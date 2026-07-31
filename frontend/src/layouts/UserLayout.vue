<template>
  <a-layout class="page-fill user-layout">
    <a-layout-header class="user-header">
      <div class="brand">异构智能无人协同平台</div>
      <div class="header-right">
        <span class="time"><ClockCircleOutlined />{{ now }}</span>
        <a-dropdown>
          <span class="user-chip"><a-avatar class="avatar" :icon="h(UserOutlined)" /> <span>{{ auth.username || '用户名' }}</span><DownOutlined /></span>
          <template #overlay>
            <a-menu>
              <a-menu-item v-if="auth.role === 'ADMIN'" @click="router.push('/admin/devices')">管理员端</a-menu-item>
              <a-menu-item @click="logout">退出登录</a-menu-item>
            </a-menu>
          </template>
        </a-dropdown>
      </div>
    </a-layout-header>
    <a-layout-content class="user-content">
      <router-view />
    </a-layout-content>
  </a-layout>
</template>

<script setup lang="ts">
import { h, onBeforeUnmount, ref } from 'vue'
import { ClockCircleOutlined, DownOutlined, UserOutlined } from '@ant-design/icons-vue'
import dayjs from 'dayjs'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

const auth = useAuthStore()
const router = useRouter()
const now = ref(dayjs().format('YYYY-MM-DD HH:mm:ss'))
const timer = window.setInterval(() => (now.value = dayjs().format('YYYY-MM-DD HH:mm:ss')), 1000)
onBeforeUnmount(() => window.clearInterval(timer))
function logout() {
  auth.logout()
  router.replace('/login')
}
</script>

<style scoped>
.user-layout { background: linear-gradient(180deg, #f7fbff 0%, #eef4fb 100%); }
.user-header {
  height: 64px;
  padding: 0 30px 0 36px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  background: rgba(248,251,255,.9);
  border-bottom: 1px solid rgba(25, 80, 140, .08);
  box-shadow: 0 1px 0 rgba(255,255,255,.86);
  backdrop-filter: blur(10px);
}
.brand {
  font-family: "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", "Noto Sans CJK SC", "Source Han Sans SC", sans-serif;
  font-size: 26px;
  line-height: 1.2;
  font-weight: 650;
  letter-spacing: 0;
  color: #111827;
  text-rendering: geometricPrecision;
  -webkit-font-smoothing: antialiased;
}
.header-right { display: flex; gap: 28px; align-items: center; color: #344054; font-size: 14px; }
.time { display: inline-flex; gap: 8px; align-items: center; }
.time :deep(.anticon) { color: #8a9ab0; font-size: 17px; }
.user-chip {
  height: 34px;
  display: inline-flex;
  gap: 8px;
  align-items: center;
  padding: 0;
  background: transparent;
  border: 0;
  cursor: pointer;
  color: #111827;
  font-weight: 600;
}
.avatar { width: 32px; height: 32px; background: #1677ff; box-shadow: 0 6px 14px rgba(22,119,255,.18); }
.user-content { height: calc(100vh - 64px); overflow: hidden; padding: 14px 18px 0; }
</style>
