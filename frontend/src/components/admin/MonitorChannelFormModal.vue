<template>
  <a-modal :open="open" :title="value?.id ? '修改监控通道' : '添加监控通道'" @ok="submit" @cancel="$emit('update:open', false)" destroy-on-close>
    <a-form layout="vertical" :model="form">
      <a-form-item label="监控名称" required><a-input v-model:value="form.monitor_name" /></a-form-item>
      <a-form-item label="WebRTC URL" required><a-input v-model:value="form.webrtc_url" /></a-form-item>
      <a-form-item label="WebRTC 用户名"><a-input v-model:value="form.username" /></a-form-item>
      <a-form-item label="WebRTC 密码"><a-input-password v-model:value="form.password" placeholder="留空则保持原密码" /></a-form-item>
      <a-form-item label="标签"><a-select v-model:value="form.tags" mode="tags" /></a-form-item>
      <a-checkbox v-if="value?.id" v-model:checked="form.clear_password">清除已保存密码</a-checkbox>
    </a-form>
  </a-modal>
</template>
<script setup lang="ts">
import { reactive, watch } from 'vue'
import type { MonitorChannel } from '@/types/monitor'
const props = defineProps<{ open: boolean; value?: MonitorChannel | null }>()
const emit = defineEmits<{ 'update:open': [value: boolean]; submit: [value: any] }>()
const form = reactive({ monitor_name: '', webrtc_url: '', username: null as string | null, password: null as string | null, tags: [] as string[], clear_password: false })
watch(() => props.value, (value) => Object.assign(form, value ? { monitor_name: value.monitor_name, webrtc_url: value.webrtc_url, username: null, password: null, tags: value.tags || [], clear_password: false } : { monitor_name: '', webrtc_url: '', username: null, password: null, tags: [], clear_password: false }), { immediate: true })
function submit() { emit('submit', { ...form, username: form.username || null, password: form.password || null }); emit('update:open', false) }
</script>

