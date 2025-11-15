<script setup lang="ts">
/**
 * 数据分析页面
 * 提供双色球历史数据的多维度分析
 */
import { message } from 'ant-design-vue'
import { useHistoryStore } from '@/stores/history'
import AnalysisParams from '@/components/analysis/AnalysisParams.vue'
import FrequencyChart from '@/components/analysis/FrequencyChart.vue'
import OddEvenChart from '@/components/analysis/OddEvenChart.vue'
import TrendChart from '@/components/analysis/TrendChart.vue'
import { getFrequencyAnalysis, getOddEvenAnalysis } from '@/api/analysis'
import type { FrequencyAnalysis, OddEvenAnalysis } from '@/types'

// 使用历史数据 Store
const historyStore = useHistoryStore()

// 加载状态
const loading = ref(false)

// 分析数据
const frequencyData = ref<FrequencyAnalysis>()
const oddEvenData = ref<OddEvenAnalysis>()

/**
 * 执行分析
 */
async function handleAnalyze(params: { periodCount: number }) {
  loading.value = true

  try {
    // 并行调用多个分析API
    const [freqRes, oddEvenRes] = await Promise.all([
      getFrequencyAnalysis({ period: params.periodCount }),
      getOddEvenAnalysis({ period: params.periodCount })
    ])
    // 处理频率分析结果
    if (freqRes) {
      frequencyData.value = freqRes
    } else {
      message.warning('频率分析数据获取失败')
    }

    // 处理奇偶比分析结果
    if (oddEvenRes) {
      oddEvenData.value = oddEvenRes
    } else {
      message.warning('奇偶比分析数据获取失败')
    }

    // 如果至少有一个成功，显示成功消息
    if (freqRes || oddEvenRes) {
      message.success('分析完成')
    } else {
      message.error('分析失败，请重试')
    }
  } catch (error) {
    console.error('分析失败:', error)
    message.error('分析失败，请检查网络连接')
  } finally {
    loading.value = false
  }
}

/**
 * 页面加载时自动执行一次分析并加载历史数据
 */
onMounted(async () => {
  handleAnalyze({ periodCount: 50 })

  // 加载最近30期的历史数据用于走势图
  try {
    await historyStore.fetchDrawings({
      page: 1,
      page_size: 30
    })
  } catch (error) {
    console.error('加载历史数据失败:', error)
  }
})
</script>

<template>
  <div class="analysis-page">
    <!-- 页面标题 -->
    <div class="page-header">
      <h1 class="page-title">数据分析</h1>
      <p class="page-description">
        基于历史开奖数据的多维度统计分析，帮助您洞察号码分布规律
      </p>
    </div>

    <!-- 分析参数 -->
    <AnalysisParams
      :loading="loading"
      @analyze="handleAnalyze"
    />

    <!-- 图表展示区域 -->
    <a-row :gutter="[16, 16]">
      <!-- 第一行：频率分析 + 奇偶比分析 -->
      <a-col :xs="24" :lg="12">
        <FrequencyChart
          :data="frequencyData"
          :loading="loading"
        />
      </a-col>

      <a-col :xs="24" :lg="12">
        <OddEvenChart
          :data="oddEvenData"
          :loading="loading"
        />
      </a-col>

      <!-- 第二行：走势图（全宽） -->
      <a-col :span="24">
        <TrendChart
          :data="historyStore.drawings"
          :loading="historyStore.loading"
        />
      </a-col>

      <!-- 第二行：预留扩展位置 -->
      <a-col :xs="24" :lg="12">
        <a-card class="placeholder-card">
          <div class="placeholder-content">
            <a-empty description="更多分析功能即将上线">
              <template #image>
                <div class="placeholder-icon">
                  <span class="icon">📊</span>
                </div>
              </template>
            </a-empty>
          </div>
        </a-card>
      </a-col>

      <a-col :xs="24" :lg="12">
        <a-card class="placeholder-card">
          <div class="placeholder-content">
            <a-empty description="敬请期待">
              <template #image>
                <div class="placeholder-icon">
                  <span class="icon">📈</span>
                </div>
              </template>
            </a-empty>
          </div>
        </a-card>
      </a-col>
    </a-row>
  </div>
</template>

<style scoped>
.analysis-page {
  padding: 24px;
  min-height: 100vh;
  background-color: #f0f2f5;
}

.page-header {
  margin-bottom: 24px;
}

.page-title {
  font-size: 24px;
  font-weight: 600;
  color: #1f2937;
  margin: 0 0 8px 0;
}

.page-description {
  font-size: 14px;
  color: #6b7280;
  margin: 0;
}

.placeholder-card {
  height: 100%;
  min-height: 400px;
}

.placeholder-content {
  height: 100%;
  min-height: 350px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.placeholder-icon {
  margin-bottom: 16px;
}

.placeholder-icon .icon {
  font-size: 64px;
  opacity: 0.5;
}

/* 响应式调整 */
@media (max-width: 768px) {
  .analysis-page {
    padding: 16px;
  }

  .page-title {
    font-size: 20px;
  }

  .placeholder-card {
    min-height: 300px;
  }

  .placeholder-content {
    min-height: 250px;
  }
}
</style>
