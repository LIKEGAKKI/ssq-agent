<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { message } from 'ant-design-vue'
import { getRecords } from '@/api/records'
import BallDisplay from '@/components/common/BallDisplay.vue'
import EmptyState from '@/components/common/EmptyState.vue'
import type { PredictionResult } from '@/types'
import type { ColumnsType } from 'ant-design-vue/es/table'

/**
 * 表格列定义
 */
const columns: ColumnsType = [
  {
    title: '期号',
    dataIndex: 'prediction_id',
    key: 'prediction_id',
    width: 120
  },
  {
    title: '预测号码',
    key: 'numbers',
    width: 350
  },
  {
    title: '策略',
    key: 'strategy',
    width: 100
  },
  {
    title: '创建时间',
    dataIndex: 'created_at',
    key: 'created_at',
    width: 180
  }
]

const router = useRouter()
const loading = ref(false)
const records = ref<PredictionResult[]>([])

/**
 * 策略显示名称映射
 */
function getStrategyLabel(strategy: string): string {
  const map: Record<string, string> = {
    conservative: '保守',
    balanced: '平衡',
    aggressive: '激进'
  }
  return map[strategy] || strategy
}

/**
 * 格式化时间显示
 */
function formatTime(dateString: string): string {
  const date = new Date(dateString)
  return date.toLocaleString('zh-CN', {
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit'
  })
}

/**
 * 加载最近记录
 */
async function loadRecords() {
  loading.value = true
  try {
    const response = await getRecords({ page: 1, page_size: 5 })

    if (response?.items) {
      records.value = response.items
    }
  } catch (error) {
    message.error('加载记录失败')
    console.error('加载记录错误:', error)
  } finally {
    loading.value = false
  }
}

/**
 * 跳转到历史记录页面
 */
function goToHistory() {
  router.push('/history')
}

onMounted(() => {
  loadRecords()
})
</script>

<template>
  <a-card title="最近预测记录" :bordered="false" class="recent-records-card">
    <template #extra>
      <a-button type="link" @click="goToHistory">
        查看更多 →
      </a-button>
    </template>

    <!-- 加载中状态 -->
    <div v-if="loading" class="flex justify-center py-8">
      <a-spin size="large" />
    </div>

    <!-- 空状态 -->
    <EmptyState
      v-else-if="records.length === 0"
      description="暂无预测记录"
    />

    <!-- 记录表格 -->
    <a-table
      v-else
      :columns="columns"
      :data-source="records"
      :pagination="false"
      :row-key="(record: PredictionResult) => record.prediction_id"
      size="middle"
    >
      <!-- 预测号码列 -->
      <template #bodyCell="{ column, record }">
        <template v-if="column.key === 'numbers'">
          <div class="flex gap-2 items-center">
            <!-- 红球 -->
            <div class="flex gap-1">
              <BallDisplay
                v-for="ball in record.numbers.red_balls"
                :key="`red-${ball}`"
                type="red"
                :number="ball"
                size="small"
              />
            </div>
            <span class="text-gray-400 mx-1">+</span>
            <!-- 蓝球 -->
            <BallDisplay
              type="blue"
              :number="record.numbers.blue_ball"
              size="small"
            />
          </div>
        </template>

        <!-- 策略列 -->
        <template v-else-if="column.key === 'strategy'">
          <a-tag :color="record.strategy === 'balanced' ? 'blue' : record.strategy === 'conservative' ? 'green' : 'orange'">
            {{ getStrategyLabel(record.strategy) }}
          </a-tag>
        </template>

        <!-- 时间列 -->
        <template v-else-if="column.key === 'created_at'">
          <span class="text-gray-600 text-sm">
            {{ formatTime(record.created_at) }}
          </span>
        </template>
      </template>
    </a-table>
  </a-card>
</template>

<style scoped>
/* Ant Design Card 已经有阴影,无需额外样式 */
</style>
