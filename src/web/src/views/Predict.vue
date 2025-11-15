<script setup lang="ts">
import { ref } from 'vue'
import { message } from 'ant-design-vue'
import { batchPredict } from '@/api/predict'
import StrategySelector from '@/components/predict/StrategySelector.vue'
import PredictionForm from '@/components/predict/PredictionForm.vue'
import ResultDisplay from '@/components/predict/ResultDisplay.vue'
import type { PredictionStrategy, PredictionResult } from '@/types'

// 响应式状态
const selectedStrategy = ref<PredictionStrategy>('balanced')
const loading = ref(false)
const results = ref<PredictionResult[]>([])

/**
 * 处理预测请求
 */
async function handlePredict(count: number) {
  loading.value = true
  results.value = []
  try {
    const response = await batchPredict({
      strategy: selectedStrategy.value,
      count
    })

    if (response?.results) {
      results.value = response.results
      message.success(`成功生成 ${results.value.length} 注号码`)
    }
  } catch (error) {
    message.error('预测失败，请重试')
    console.error('预测错误:', error)
  } finally {
    loading.value = false
  }
}

/**
 * 清空预测结果
 */
function handleClear() {
  results.value = []
}
</script>

<template>
  <div class="predict-container">
    <h1 class="page-title">号码预测</h1>

    <!-- 主内容区域 -->
    <a-row :gutter="[16, 16]">
      <!-- 左侧：策略选择和预测表单 -->
      <a-col :xs="24" :lg="10">
        <div class="left-panel">
          <!-- 策略选择器 -->
          <div class="panel-section">
            <StrategySelector v-model="selectedStrategy" />
          </div>

          <!-- 预测表单 -->
          <div class="panel-section">
            <PredictionForm
              :strategy="selectedStrategy"
              :loading="loading"
              @submit="handlePredict"
            />
          </div>
        </div>
      </a-col>

      <!-- 右侧：预测结果展示 -->
      <a-col :xs="24" :lg="14">
        <div class="right-panel">
          <ResultDisplay
            :results="results"
            @clear="handleClear"
          />
        </div>
      </a-col>
    </a-row>
  </div>
</template>

<style scoped>
.predict-container {
  padding: 24px;
  min-height: calc(100vh - 120px);
}

.page-title {
  font-size: 28px;
  font-weight: 700;
  margin: 0 0 24px 0;
  color: #111827;
}

.left-panel,
.right-panel {
  display: flex;
  flex-direction: column;
  gap: 24px;
}

.panel-section {
  width: 100%;
}

/* 响应式设计 */
@media (max-width: 992px) {
  .predict-container {
    padding: 16px;
  }

  .page-title {
    font-size: 24px;
    margin-bottom: 16px;
  }

  .left-panel,
  .right-panel {
    gap: 16px;
  }
}

@media (max-width: 576px) {
  .page-title {
    font-size: 20px;
  }
}
</style>
