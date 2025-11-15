import apiClient from './client'
import type { ApiResponse, PaginatedResponse, PredictionResult, DashboardStats } from '@/types'

interface GetRecordsParams {
  page?: number
  page_size?: number
  strategy?: string
}

/**
 * 获取预测记录列表
 */
export function getRecords(params: GetRecordsParams = {}) {
  return apiClient.get<ApiResponse<PaginatedResponse<PredictionResult>>>('/records/predictions', {
    params
  })
}

/**
 * 获取预测统计
 */
export function getStats() {
  return apiClient.get<ApiResponse<{
    total_predictions: number
    verified_predictions: number
    winning_predictions: number
  }>>('/records/stats')
}

/**
 * 删除预测记录
 */
export function deleteRecord(recordId: string) {
  return apiClient.delete<ApiResponse>(`/records/predictions/${recordId}`)
}

/**
 * 获取仪表盘统计数据
 */
export function getDashboardStats() {
  return apiClient.get<ApiResponse<DashboardStats>>('/records/dashboard-stats')
}
