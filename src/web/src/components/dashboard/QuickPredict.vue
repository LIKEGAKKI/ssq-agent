<script setup lang="ts">
import { ref } from 'vue'
import { message } from 'ant-design-vue'
import { predict } from '@/api/predict'
import BallDisplay from '@/components/common/BallDisplay.vue'
import type { PredictionStrategy, PredictionResult } from '@/types'

/**
 * 策略选项配置
 */
const strategyOptions = [
  { value: 'conservative' as const, label: '保守策略', description: '基于历史高频号码' },
  { value: 'balanced' as const, label: '平衡策略', description: '综合多种分析方法' },
  { value: 'aggressive' as const, label: '激进策略', description: '关注冷门号码组合' }
]

// 响应式数据
const selectedStrategy = ref<PredictionStrategy>('balanced')
const loading = ref(false)
const predictionResult = ref<PredictionResult | null>(null)

/**
 * 执行快速预测
 */
async function handleQuickPredict() {
  loading.value = true
  predictionResult.value = null

  try {
    const response = await predict({
      strategy: selectedStrategy.value
    })

    if (response) {
      predictionResult.value = response
      message.success('预测成功!')
    }
  } catch (error) {
    message.error('预测失败，请稍后重试')
    console.error('预测错误:', error)
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <a-card title="快速预测" :bordered="false" class="quick-predict-card">
    <div class="space-y-4">
      <!-- 策略选择 -->
      <div>
        <label class="block text-sm font-medium text-gray-700 mb-2">
          选择预测策略
        </label>
        <a-select
          v-model:value="selectedStrategy"
          class="w-full"
          size="large"
          :disabled="loading"
        >
          <a-select-option
            v-for="option in strategyOptions"
            :key="option.value"
            :value="option.value"
          >
            <div class="flex flex-col">
              <span class="font-medium">{{ option.label }}</span>
              <span class="text-xs text-gray-500">{{ option.description }}</span>
            </div>
          </a-select-option>
        </a-select>
      </div>

      <!-- 预测按钮 -->
      <a-button
        type="primary"
        size="large"
        block
        :loading="loading"
        @click="handleQuickPredict"
      >
        {{ loading ? '预测中...' : '快速预测' }}
      </a-button>

      <!-- 预测结果展示 -->
      <div v-if="predictionResult" class="prediction-result">
        <a-divider>预测结果</a-divider>

        <!-- 红球显示 -->
        <div class="mb-4">
          <div class="text-sm text-gray-600 mb-2">红球</div>
          <div class="flex gap-2 justify-center">
            <BallDisplay
              v-for="ball in predictionResult.red_balls"
              :key="`red-${ball}`"
              type="red"
              :number="ball"
              size="medium"
              :animated="true"
            />
          </div>
        </div>

        <!-- 蓝球显示 -->
        <div>
          <div class="text-sm text-gray-600 mb-2">蓝球</div>
          <div class="flex justify-center">
            <BallDisplay
              type="blue"
              :number="predictionResult.blue_ball"
              size="medium"
              :animated="true"
            />
          </div>
        </div>

        <!-- 信心度显示 -->
        <div v-if="predictionResult.confidence" class="mt-4 text-center">
          <span class="text-sm text-gray-600">
            信心度:
            <span class="font-medium text-blue-600">
              {{ (predictionResult.confidence * 100).toFixed(1) }}%
            </span>
          </span>
        </div>
      </div>
    </div>
  </a-card>
</template>

<style scoped>
.prediction-result {
  background-color: #f9fafb;
  border-radius: 8px;
  padding: 16px;
}
</style>
