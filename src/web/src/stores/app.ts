import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { getLatestDrawing } from '@/api/history'
import type { SSQDrawing } from '@/types'

export const useAppStore = defineStore('app', () => {
  // 状态
  const latestDrawing = ref<SSQDrawing | null>(null)
  const loading = ref(false)
  const sidebarCollapsed = ref(false)

  // 计算属性
  const hasLatestDrawing = computed(() => latestDrawing.value !== null)

  // 获取最新开奖数据
  async function fetchLatestDrawing() {
    loading.value = true
    try {
      const response = await getLatestDrawing(1)
      if (response?.drawings && response.drawings.length > 0) {
        latestDrawing.value = response.drawings[0]
      }
    } catch (error) {
      console.error('获取最新开奖失败:', error)
    } finally {
      loading.value = false
    }
  }

  // 切换侧边栏
  function toggleSidebar() {
    sidebarCollapsed.value = !sidebarCollapsed.value
  }

  return {
    latestDrawing,
    loading,
    sidebarCollapsed,
    hasLatestDrawing,
    fetchLatestDrawing,
    toggleSidebar
  }
})
