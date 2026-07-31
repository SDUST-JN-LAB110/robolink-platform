<template>
  <a-modal :open="open" title="视频流配置" @ok="submit" @cancel="$emit('update:open', false)" destroy-on-close>
    <a-form layout="vertical" :model="form">
      <a-form-item label="视频流类型" required><a-select v-model:value="form.stream_type" :options="streamOptions" /></a-form-item>
      <a-form-item label="协议类型" required>
        <a-radio-group v-model:value="form.protocol">
          <a-radio-button value="HTTP">HTTP</a-radio-button>
          <a-radio-button value="WEBRTC">WEBRTC</a-radio-button>
        </a-radio-group>
      </a-form-item>
      <a-form-item label="视频流 URL" required>
        <a-input v-model:value="form.url_template" />
        <div class="muted">可以使用 {device_ip} 作为设备 IP 占位符，例如：http://{device_ip}:8889/rgb/whep</div>
      </a-form-item>
      <a-form-item label="视频流账号"><a-input v-model:value="form.username" /></a-form-item>
      <a-form-item label="视频流密码"><a-input-password v-model:value="form.password" placeholder="留空则保持原密码" /></a-form-item>
      <a-checkbox v-model:checked="form.clear_password">清除已保存密码</a-checkbox>
    </a-form>
  </a-modal>
</template>

<script setup lang="ts">
import { reactive, watch } from 'vue'
import type { DeviceStreamPayload } from '@/types/device'

const props = defineProps<{ open: boolean; value?: DeviceStreamPayload | null }>()
const emit = defineEmits<{ 'update:open': [value: boolean]; submit: [value: DeviceStreamPayload] }>()
const streamOptions = [
  { label: '原 RGB 视频流', value: 'RGB' },
  { label: '红外视频流', value: 'INFRARED' },
  { label: '深度视频流', value: 'DEPTH' },
  { label: '雷达视频流', value: 'RADAR' },
]
const form = reactive<DeviceStreamPayload>({ stream_type: 'RGB', protocol: 'WEBRTC', url_template: '', username: null, password: null, clear_password: false })
watch(() => props.value, (value) => Object.assign(form, value || { stream_type: 'RGB', protocol: 'WEBRTC', url_template: '', username: null, password: null, clear_password: false }), { immediate: true })
function submit() {
  emit('submit', { ...form })
  emit('update:open', false)
}
</script>
