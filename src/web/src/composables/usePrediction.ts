import { ref } from 'vue'
import { message } from 'ant-design-vue'
import { batchPredict } from '@/api/predict'
import { usePredictStore } from '@/stores/predict'
import type { BatchPredictRequest, PredictionResult } from '@/types'

/**
 * 预测逻辑封装
 */
export function usePrediction() {
  const predictStore = usePredictStore()
  const loading = ref(false)
  const results = ref<PredictionResult[]>([])

  /**
   * 生成预测
   */
  async function generatePrediction(params: BatchPredictRequest) {
    loading.value = true
    try {
      const data = await predictStore.generatePredictions(params)
      results.value = data
      message.success(`成功生成 ${data.length} 组预测`)
      return data
    } catch (error) {
      message.error('预测生成失败，请稍后重试')
      throw error
    } finally {
      loading.value = false
    }
  }

  /**
   * 清空预测结果
   */
  function clearResults() {
    results.value = []
    predictStore.clearPredictions()
  }

  return {
    loading,
    results,
    generatePrediction,
    clearResults
  }
}
