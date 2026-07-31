<template>
  <a-modal :open="open" title="确认批量删除" ok-text="确认删除" @ok="submit" @cancel="$emit('update:open', false)" destroy-on-close>
    <a-alert type="warning" show-icon message="请输入当前管理员登录密码后执行删除" />
    <a-input-password v-model:value="password" style="margin-top: 16px" autocomplete="current-password" />
  </a-modal>
</template>
<script setup lang="ts">
import { ref } from 'vue'
defineProps<{ open: boolean }>()
const emit = defineEmits<{ 'update:open': [value: boolean]; submit: [password: string] }>()
const password = ref('')
function submit() { emit('submit', password.value); password.value = ''; emit('update:open', false) }
</script>

