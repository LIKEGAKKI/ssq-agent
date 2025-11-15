import apiClient from './client'
import type {
  ApiResponse,
  PredictRequest,
  BatchPredictRequest,
  PredictionResult
} from '@/types'

/**
 * 单次预测
 */
export function predict(data: PredictRequest) {
  return apiClient.post<ApiResponse<PredictionResult>>('/predict/single', data)
}

/**
 * 批量预测
 */
export function batchPredict(data: BatchPredictRequest) {
  return apiClient.post<ApiResponse<{ results: PredictionResult[] }>>('/predict/batch', data)
}

/**
 * 获取可用策略列表
 */
export function getStrategies() {
  return apiClient.get<ApiResponse<{ strategies: Array<{ name: string; display_name: string; description: string }> }>>('/predict/strategies')
}
