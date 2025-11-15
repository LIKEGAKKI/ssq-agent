<script setup lang="ts">
import zhCN from 'ant-design-vue/es/locale/zh_CN'
import dayjs from 'dayjs'
import 'dayjs/locale/zh-cn'
import AppLayout from '@/components/layout/AppLayout.vue'

dayjs.locale('zh-cn')
</script>

<template>
  <a-config-provider :locale="zhCN">
    <div id="app">
      <AppLayout />
    </div>
  </a-config-provider>
</template>

<style scoped>
#app {
  min-height: 100vh;
}
</style>
