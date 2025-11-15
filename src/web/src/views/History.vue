<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { message } from 'ant-design-vue'
import { useHistoryStore } from '@/stores/history'
import { updateDrawings } from '@/api/history'
import DataFilters from '@/components/history/DataFilters.vue'
import DrawingTable from '@/components/history/DrawingTable.vue'
import type { FilterParams } from '@/components/history/DataFilters.vue'

// 使用历史数据 Store
const historyStore = useHistoryStore()

// 筛选参数
const filterParams = ref<FilterParams>({})

// 更新数据的加载状态
const updateLoading = ref(false)

/**
 * 处理查询操作
 */
async function handleSearch(params: FilterParams) {
  filterParams.value = params

  try {
    await historyStore.fetchDrawings({
      page: 1,
      page_size: historyStore.pageSize,
      start_date: params.startDate,
      end_date: params.endDate,
      // 注意: API 中没有 period 参数,如果需要按期号查询,需要调整 API
    })

    // 如果有期号查询,需要特殊处理
    if (params.period) {
      // 因为 API 不支持 period 参数,这里通过客户端过滤
      // 实际项目中应该由后端支持
      message.warning('期号查询功能需要后端支持,当前仅显示日期范围结果')
    }
  } catch (error) {
    message.error('查询失败,请稍后重试')
    console.error('查询历史数据失败:', error)
  }
}

/**
 * 处理重置操作
 */
async function handleReset() {
  filterParams.value = {}

  try {
    await historyStore.fetchDrawings({
      page: 1,
      page_size: historyStore.pageSize
    })
    message.success('已重置筛选条件')
  } catch (error) {
    message.error('重置失败,请稍后重试')
    console.error('重置筛选失败:', error)
  }
}

/**
 * 处理手动更新数据
 */
async function handleUpdate() {
  updateLoading.value = true

  try {
    const response = await updateDrawings()
    if (response.new_count !== undefined) {
      message.success(`数据更新成功,新增 ${response.new_count} 条记录`)
    } else {
      message.success('数据更新成功')
    }

    // 刷新列表
    await historyStore.fetchDrawings({
      page: historyStore.currentPage,
      page_size: historyStore.pageSize,
      start_date: filterParams.value.startDate,
      end_date: filterParams.value.endDate
    })
  } catch (error) {
    message.error('更新数据失败,请稍后重试')
    console.error('更新数据失败:', error)
  } finally {
    updateLoading.value = false
  }
}

/**
 * 处理分页改变
 */
async function handlePageChange(page: number, pageSize: number) {
  try {
    await historyStore.fetchDrawings({
      page,
      page_size: pageSize,
      start_date: filterParams.value.startDate,
      end_date: filterParams.value.endDate
    })
  } catch (error) {
    message.error('加载数据失败,请稍后重试')
    console.error('分页加载失败:', error)
  }
}

/**
 * 组件挂载时加载初始数据
 */
onMounted(async () => {
  try {
    await historyStore.fetchDrawings({
      page: 1,
      page_size: 20
    })
  } catch (error) {
    message.error('加载历史数据失败,请稍后重试')
    console.error('初始化加载失败:', error)
  }
})
</script>

<template>
  <div class="history-page">
    <!-- 页面标题 -->
    <div class="page-header">
      <h1 class="page-title">历史数据</h1>
    </div>

    <!-- 筛选器 -->
    <div class="section-spacing">
      <DataFilters
        :loading="historyStore.loading || updateLoading"
        @search="handleSearch"
        @reset="handleReset"
        @update="handleUpdate"
      />
    </div>

    <!-- 数据表格 -->
    <div class="section-spacing">
      <DrawingTable
        :data-source="historyStore.drawings"
        :loading="historyStore.loading"
        :total="historyStore.total"
        :current-page="historyStore.currentPage"
        :page-size="historyStore.pageSize"
        @page-change="handlePageChange"
      />
    </div>
  </div>
</template>

<style scoped>
.history-page {
  padding: 24px;
  min-height: 100vh;
  background-color: #f5f5f5;
}

.page-header {
  margin-bottom: 24px;
}

.page-title {
  font-size: 24px;
  font-weight: 600;
  color: #1f2937;
  margin: 0;
}

.section-spacing {
  margin-bottom: 24px;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .history-page {
    padding: 16px;
  }

  .page-title {
    font-size: 20px;
  }

  .section-spacing {
    margin-bottom: 16px;
  }
}
</style>
