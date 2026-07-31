<template>
  <a-result status="403" title="无权限访问" sub-title="当前账号无法访问管理员页面">
    <template #extra><a-button type="primary" @click="$router.replace('/dashboard')">返回用户中控台</a-button></template>
  </a-result>
</template>

