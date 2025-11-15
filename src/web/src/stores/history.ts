import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { getDrawings } from '@/api/history'
import type { SSQDrawing } from '@/types'

export const useHistoryStore = defineStore('history', () => {
  // 状态
  const drawings = ref<SSQDrawing[]>([])
  const loading = ref(false)
  const total = ref(0)
  const currentPage = ref(1)
  const pageSize = ref(20)

  // 计算属性
  const totalPages = computed(() => Math.ceil(total.value / pageSize.value))
  const hasMore = computed(() => currentPage.value < totalPages.value)

  // 获取历史数据
  async function fetchDrawings(params?: {
    page?: number
    page_size?: number
    year?: number
    start_date?: string
    end_date?: string
  }) {
    loading.value = true
    try {
      const response = await getDrawings({
        page: params?.page || currentPage.value,
        page_size: params?.page_size || pageSize.value,
        ...params
      })
      if (response) {
        drawings.value = response.items
        total.value = response.pagination.total_items
        currentPage.value = response.pagination.page
      }
    } catch (error) {
      console.error('获取历史数据失败:', error)
      throw error
    } finally {
      loading.value = false
    }
  }

  // 设置分页
  function setPage(page: number) {
    currentPage.value = page
  }

  function setPageSize(size: number) {
    pageSize.value = size
    currentPage.value = 1
  }

  // 重置状态
  function reset() {
    drawings.value = []
    currentPage.value = 1
    pageSize.value = 20
    total.value = 0
  }

  return {
    drawings,
    loading,
    total,
    currentPage,
    pageSize,
    totalPages,
    hasMore,
    fetchDrawings,
    setPage,
    setPageSize,
    reset
  }
})
