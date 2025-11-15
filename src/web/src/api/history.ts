import apiClient from './client'
import type { ApiResponse, PaginatedResponse, SSQDrawing } from '@/types'

interface GetDrawingsParams {
  page?: number
  page_size?: number
  year?: number
  start_date?: string
  end_date?: string
  sort?: 'asc' | 'desc'
}

/**
 * 获取历史开奖数据
 */
export function getDrawings(params: GetDrawingsParams = {}) {
  return apiClient.get<ApiResponse<PaginatedResponse<SSQDrawing>>>('/history/list', { params })
}

/**
 * 获取最新开奖
 */
export function getLatestDrawing(limit = 1) {
  return apiClient.get<ApiResponse<{ drawings: SSQDrawing[] }>>('/history/latest', {
    params: { limit }
  })
}

/**
 * 获取指定期号的开奖数据
 */
export function getDrawingByPeriod(period: string) {
  return apiClient.get<ApiResponse<SSQDrawing>>(`/history/${period}`)
}

/**
 * 手动更新历史数据
 */
export function updateDrawings() {
  return apiClient.post<ApiResponse<{ new_count: number }>>('/history/update', {
    mode: 'incremental'
  })
}
