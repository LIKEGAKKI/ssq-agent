import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { batchPredict } from '@/api/predict'
import type { PredictionResult, PredictionStrategy, BatchPredictRequest } from '@/types'

export const usePredictStore = defineStore('predict', () => {
  // 状态
  const predictions = ref<PredictionResult[]>([])
  const currentStrategy = ref<PredictionStrategy>('balanced')
  const predicting = ref(false)

  // 计算属性
  const totalPredictions = computed(() => predictions.value.length)
  const latestPrediction = computed(() => predictions.value[0] || null)

  // 生成预测
  async function generatePredictions(params: BatchPredictRequest) {
    predicting.value = true
    try {
      const response = await batchPredict(params)
      if (response?.results) {
        predictions.value = response.results
      }
      return response?.results || []
    } catch (error) {
      console.error('生成预测失败:', error)
      throw error
    } finally {
      predicting.value = false
    }
  }

  // 清空预测
  function clearPredictions() {
    predictions.value = []
  }

  // 设置策略
  function setStrategy(strategy: PredictionStrategy) {
    currentStrategy.value = strategy
  }

  return {
    predictions,
    currentStrategy,
    predicting,
    totalPredictions,
    latestPrediction,
    generatePredictions,
    clearPredictions,
    setStrategy
  }
})
