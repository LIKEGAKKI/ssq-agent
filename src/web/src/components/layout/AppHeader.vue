<script setup lang="ts">
import { useRouter } from 'vue-router'
import { useAppStore } from '@/stores/app'
import { MenuFoldOutlined, MenuUnfoldOutlined } from '@ant-design/icons-vue'

const router = useRouter()
const appStore = useAppStore()

const menuItems = [
  { key: '/', label: '首页', path: '/' },
  { key: '/predict', label: '预测', path: '/predict' },
  { key: '/history', label: '历史', path: '/history' },
  { key: '/analysis', label: '分析', path: '/analysis' }
]

const currentPath = computed(() => router.currentRoute.value.path)
const selectedKeys = computed(() => [currentPath.value])

function handleMenuClick(path: string) {
  router.push(path)
}
</script>

<template>
  <a-layout-header class="header">
    <div class="header-content">
      <div class="left">
        <component
          :is="appStore.sidebarCollapsed ? MenuUnfoldOutlined : MenuFoldOutlined"
          class="trigger"
          @click="appStore.toggleSidebar"
        />
        <div class="logo">
          <span class="text-2xl font-bold text-white">双色球预测系统</span>
        </div>
      </div>
      <a-menu
        :selectedKeys="selectedKeys"
        mode="horizontal"
        theme="dark"
        class="menu"
      >
        <a-menu-item
          v-for="item in menuItems"
          :key="item.key"
          @click="handleMenuClick(item.path)"
        >
          {{ item.label }}
        </a-menu-item>
      </a-menu>
    </div>
  </a-layout-header>
</template>

<style scoped>
.header {
  background: #001529;
  padding: 0;
  line-height: 64px;
}

.header-content {
  display: flex;
  justify-content: space-between;
  align-items: center;
  height: 100%;
  padding: 0 24px;
}

.left {
  display: flex;
  align-items: center;
  gap: 16px;
}

.trigger {
  font-size: 18px;
  cursor: pointer;
  color: white;
  transition: color 0.3s;
}

.trigger:hover {
  color: #1890ff;
}

.logo {
  color: white;
}

.menu {
  background: transparent;
  border-bottom: none;
  line-height: 64px;
}
</style>
