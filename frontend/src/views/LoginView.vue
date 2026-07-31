<template>
  <div class="login-page">
    <a-card class="login-card">
      <div class="login-title">异构智能无人协同平台</div>
      <div class="login-subtitle">统一无人设备协同管理入口</div>
      <a-form layout="vertical" :model="form" @finish="submit">
        <a-form-item label="用户名" name="username" :rules="[{ required: true, message: '请输入用户名' }]">
          <a-input v-model:value="form.username" class="login-input" autocomplete="username" />
        </a-form-item>
        <a-form-item label="密码" name="password" :rules="[{ required: true, message: '请输入密码' }]">
          <a-input-password v-model:value="form.password" class="login-input" autocomplete="current-password" />
        </a-form-item>
        <a-button type="primary" html-type="submit" block :loading="loading">登录</a-button>
      </a-form>
    </a-card>
  </div>
</template>

<script setup lang="ts">
import { reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

const form = reactive({ username: 'admin', password: 'admin123' })
const loading = ref(false)
const auth = useAuthStore()
const router = useRouter()
async function submit() {
  loading.value = true
  try {
    await auth.login(form.username, form.password)
    router.replace(auth.role === 'ADMIN' ? '/admin/devices' : '/dashboard')
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.login-page {
  min-height: 100vh;
  display: grid;
  place-items: center;
  padding: 32px;
  background:
    linear-gradient(90deg, rgba(22,119,255,.045) 1px, transparent 1px),
    linear-gradient(0deg, rgba(22,119,255,.045) 1px, transparent 1px),
    radial-gradient(circle at 50% 42%, rgba(22,119,255,.11), transparent 34%),
    linear-gradient(180deg, #f7fbff 0%, #eef4fb 100%);
  background-size: 42px 42px, 42px 42px, auto, auto;
}
.login-card {
  width: min(520px, calc(100vw - 48px));
  border: 1px solid #e8eef7;
  border-radius: 12px;
  box-shadow:
    0 0 0 1px rgba(22,119,255,.06),
    0 0 28px rgba(22,119,255,.10),
    0 18px 46px rgba(16, 24, 40, .08);
}
.login-card :deep(.ant-card-body) {
  padding: 34px 38px 36px;
}
.login-title {
  color: #111827;
  font-size: 26px;
  line-height: 1.2;
  font-weight: 750;
  text-align: center;
}
.login-subtitle {
  margin: 10px 0 30px;
  color: #667085;
  font-size: 14px;
  text-align: center;
}
.login-card :deep(.ant-form-item) {
  margin-bottom: 22px;
}
.login-card :deep(.ant-form-item-label > label) {
  color: #344054;
  font-weight: 650;
}
.login-card :deep(.login-input.ant-input),
.login-card :deep(.login-input.ant-input-affix-wrapper) {
  width: 100%;
  height: 44px;
  padding: 8px 13px;
  border-radius: 8px;
  font-size: 15px;
  line-height: 26px;
}
.login-card :deep(.login-input.ant-input-affix-wrapper) {
  display: inline-flex;
  align-items: center;
}
.login-card :deep(.login-input.ant-input-affix-wrapper > input.ant-input) {
  height: 26px;
  padding: 0;
  font-size: 15px;
  line-height: 26px;
}
.login-card :deep(.login-input.ant-input-affix-wrapper .ant-input-suffix) {
  margin-inline-start: 8px;
}
.login-card :deep(.ant-btn) {
  height: 46px;
  margin-top: 4px;
  border-radius: 8px;
  font-size: 16px;
  font-weight: 650;
  box-shadow: 0 10px 20px rgba(22,119,255,.18);
}
</style>
