// ==================== 基础数据类型 ====================

/**
 * 双色球号码
 */
export interface SSQNumbers {
  red_balls: number[]  // 6个红球 (1-33)
  blue_ball: number    // 1个蓝球 (1-16)
}

/**
 * 历史开奖记录
 */
export interface SSQDrawing extends SSQNumbers {
  period: string       // 期号，如 "2025012"
  draw_date: string    // 开奖日期，如 "2025-01-13"
}

// ==================== 预测相关类型 ====================

/**
 * 预测策略类型
 */
export type PredictionStrategy = 'conservative' | 'balanced' | 'aggressive'

/**
 * 单次预测请求
 */
export interface PredictRequest {
  strategy: PredictionStrategy
  reference_periods?: number  // 参考历史期数，默认 100
  include_reasoning?: boolean // 是否包含推理过程
}

/**
 * 批量预测请求
 */
export interface BatchPredictRequest {
  count: number  // 生成预测组数 (1-10)
  strategy: PredictionStrategy
  reference_periods?: number
}

/**
 * 预测结果
 */
export interface PredictionResult {
  prediction_id: string
  red_balls: number[]  // 6个红球 (1-33)
  blue_ball: number
  strategy: PredictionStrategy
  confidence?: number
  reasoning?: string
  created_at: string
}

// ==================== 分析相关类型 ====================

/**
 * 频率分析结果
 */
export interface FrequencyAnalysis {
  red_ball_frequency: Array<{
    ball: number
    count: number
    frequency: number
    rank: number
    is_hot: boolean
    is_cold: boolean
  }>
  blue_ball_frequency: Array<{
    ball: number
    count: number
    frequency: number
    rank: number
    is_hot: boolean
    is_cold: boolean
  }>
  hot_red_balls: number[]
  cold_red_balls: number[]
  hot_blue_balls: number[]
  cold_blue_balls: number[]
}

/**
 * 奇偶比分析
 */
export interface OddEvenAnalysis {
  ratio_distribution: Array<{
    ratio: string
    count: number
    frequency: number
    percentage: number
  }>
  most_common_ratio: string
  avg_odd_count: number
  avg_even_count: number
  recommendation: string
}

/**
 * 综合分析报告
 */
export interface AnalysisReport {
  report_id: string
  generated_at: string
  analysis_period: number
  total_drawings: number
  frequency: FrequencyAnalysis
  odd_even: OddEvenAnalysis
  key_insights: string[]
}

// ==================== API 响应类型 ====================

/**
 * 标准 API 响应
 */
export interface ApiResponse<T = unknown> {
  success: boolean
  data?: T
  message?: string
  timestamp?: string
  error_code?: string
  error_message?: string
}

/**
 * 分页响应
 */
export interface PaginatedResponse<T = unknown> {
  items: T[]
  pagination: {
    page: number
    page_size: number
    total_items: number
    total_pages: number
    has_next: boolean
    has_prev: boolean
  }
}

// ==================== 统计数据类型 ====================

/**
 * 仪表盘统计数据
 */
export interface DashboardStats {
  total_predictions: number      // 总预测次数
  today_predictions: number       // 今日预测次数
  latest_period: string           // 最新期号
  last_update: string             // 数据更新时间
}

// ==================== 组件 Props 类型 ====================

/**
 * BallDisplay 组件 Props
 */
export interface BallDisplayProps {
  type: 'red' | 'blue'
  number: number
  size?: 'small' | 'medium' | 'large'
  animated?: boolean
}

/**
 * StatCard 组件 Props
 */
export interface StatCardProps {
  title: string
  value: string | number
  icon: string
  color?: string
}
