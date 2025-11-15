<script setup lang="ts">
import { useRouter } from 'vue-router'
import {
  DashboardOutlined,
  ThunderboltOutlined,
  HistoryOutlined,
  BarChartOutlined
} from '@ant-design/icons-vue'

interface Props {
  collapsed?: boolean
}

defineProps<Props>()

const router = useRouter()

const menuItems = [
  { key: '/', icon: DashboardOutlined, label: '首页仪表盘' },
  { key: '/predict', icon: ThunderboltOutlined, label: '预测功能' },
  { key: '/history', icon: HistoryOutlined, label: '历史数据' },
  { key: '/analysis', icon: BarChartOutlined, label: '数据分析' }
]

const currentPath = computed(() => router.currentRoute.value.path)
const selectedKeys = computed(() => [currentPath.value])

function handleMenuClick(path: string) {
  router.push(path)
}
</script>

<template>
  <a-layout-sider
    :collapsed="collapsed"
    :trigger="null"
    collapsible
    theme="light"
    width="200"
  >
    <a-menu
      :selectedKeys="selectedKeys"
      mode="inline"
      class="menu"
    >
      <a-menu-item
        v-for="item in menuItems"
        :key="item.key"
        @click="handleMenuClick(item.key)"
      >
        <component :is="item.icon" />
        <span>{{ item.label }}</span>
      </a-menu-item>
    </a-menu>
  </a-layout-sider>
</template>

<style scoped>
.menu {
  height: calc(100vh - 64px);
  border-right: 1px solid #f0f0f0;
}
</style>
