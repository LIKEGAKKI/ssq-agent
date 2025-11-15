<script setup lang="ts">
import { ref, onMounted, computed } from 'vue'
import { message } from 'ant-design-vue'
import {
  RocketOutlined,
  CalendarOutlined,
  NumberOutlined,
  ClockCircleOutlined
} from '@ant-design/icons-vue'
import { useAppStore } from '@/stores/app'
import { getDashboardStats } from '@/api/records'
import StatCard from '@/components/common/StatCard.vue'
import LatestDrawing from '@/components/dashboard/LatestDrawing.vue'
import QuickPredict from '@/components/dashboard/QuickPredict.vue'
import RecentRecords from '@/components/dashboard/RecentRecords.vue'
import type { DashboardStats } from '@/types'

const appStore = useAppStore()

// 响应式数据
const loading = ref(false)
const stats = ref<DashboardStats>({
  total_predictions: 0,
  today_predictions: 0,
  latest_period: '-',
  last_update: '-'
})

/**
 * 格式化更新时间
 */
const formattedUpdateTime = computed(() => {
  if (!stats.value.last_update || stats.value.last_update === '-') {
    return '-'
  }
  const date = new Date(stats.value.last_update)
  return date.toLocaleString('zh-CN', {
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit'
  })
})

/**
 * 加载仪表盘数据
 */
async function loadDashboardData() {
  loading.value = true
  try {
    // 并行加载统计数据和最新开奖
    const [statsResponse] = await Promise.all([
      getDashboardStats(),
      appStore.fetchLatestDrawing()
    ])

    if (statsResponse) {
      stats.value = statsResponse
    }
  } catch (error) {
    message.error('加载数据失败，请刷新重试')
    console.error('加载仪表盘数据错误:', error)
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  loadDashboardData()
})
</script>

<template>
  <div class="dashboard-container">
    <h1 class="text-3xl font-bold mb-6 text-gray-800">首页仪表盘</h1>

    <!-- 统计卡片 -->
    <a-row :gutter="[16, 16]" class="row-spacing">
      <a-col :xs="24" :sm="12" :lg="6">
        <StatCard
          title="总预测次数"
          :value="stats.total_predictions"
          color="blue"
        >
          <template #icon>
            <RocketOutlined />
          </template>
        </StatCard>
      </a-col>

      <a-col :xs="24" :sm="12" :lg="6">
        <StatCard
          title="今日预测"
          :value="stats.today_predictions"
          color="green"
        >
          <template #icon>
            <CalendarOutlined />
          </template>
        </StatCard>
      </a-col>

      <a-col :xs="24" :sm="12" :lg="6">
        <StatCard
          title="最新期号"
          :value="stats.latest_period"
          color="orange"
        >
          <template #icon>
            <NumberOutlined />
          </template>
        </StatCard>
      </a-col>

      <a-col :xs="24" :sm="12" :lg="6">
        <StatCard
          title="数据更新时间"
          :value="formattedUpdateTime"
          color="purple"
        >
          <template #icon>
            <ClockCircleOutlined />
          </template>
        </StatCard>
      </a-col>
    </a-row>

    <!-- 最新开奖和快速预测 -->
    <a-row :gutter="[16, 16]" class="row-spacing">
      <a-col :xs="24" :lg="12">
        <LatestDrawing
          :drawing="appStore.latestDrawing"
          :loading="loading"
        />
      </a-col>

      <a-col :xs="24" :lg="12">
        <QuickPredict />
      </a-col>
    </a-row>

    <!-- 最近预测记录 -->
    <a-row :gutter="[16, 16]">
      <a-col :span="24">
        <RecentRecords />
      </a-col>
    </a-row>
  </div>
</template>

<style scoped>
.dashboard-container {
  padding: 24px;
}

/* 行间距 - 每个 a-row 之间的间距 */
.row-spacing {
  margin-bottom: 24px;
}

/* 响应式调整 */
@media (max-width: 768px) {
  .dashboard-container {
    padding: 16px;
  }

  .row-spacing {
    margin-bottom: 16px;
  }

  h1 {
    font-size: 24px;
    margin-bottom: 16px;
  }
}
</style>
