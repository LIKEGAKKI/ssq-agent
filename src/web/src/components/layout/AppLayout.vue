<script setup lang="ts">
import { useAppStore } from '@/stores/app'
import AppHeader from './AppHeader.vue'
import AppSidebar from './AppSidebar.vue'
import AppFooter from './AppFooter.vue'

const appStore = useAppStore()
</script>

<template>
  <a-layout class="min-h-screen">
    <AppHeader />
    <a-layout>
      <AppSidebar :collapsed="appStore.sidebarCollapsed" />
      <a-layout-content class="content">
        <div class="content-wrapper">
          <router-view />
        </div>
        <AppFooter />
      </a-layout-content>
    </a-layout>
  </a-layout>
</template>

<style scoped>
.content {
  background: #f0f2f5;
}

.content-wrapper {
  padding: 24px;
  min-height: calc(100vh - 64px - 69px);
}
</style>
