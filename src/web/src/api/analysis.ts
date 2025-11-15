import apiClient from './client'
import type { ApiResponse, FrequencyAnalysis, OddEvenAnalysis, AnalysisReport } from '@/types'

interface AnalysisParams {
  period?: number
}

/**
 * 获取频率分析
 */
export function getFrequencyAnalysis(params: AnalysisParams = {}) {
  return apiClient.post<ApiResponse<FrequencyAnalysis>>('/analysis/frequency', params)
}

/**
 * 获取奇偶比分析
 */
export function getOddEvenAnalysis(params: AnalysisParams = {}) {
  return apiClient.post<ApiResponse<OddEvenAnalysis>>('/analysis/odd-even', params)
}

/**
 * 获取综合分析报告
 */
export function getAnalysisReport(params: AnalysisParams = {}) {
  return apiClient.post<ApiResponse<AnalysisReport>>('/analysis/report', params)
}
