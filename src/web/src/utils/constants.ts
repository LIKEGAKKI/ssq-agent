/**
 * 预测策略配置
 */
export const STRATEGY_OPTIONS = [
  {
    value: 'conservative',
    label: '保守策略',
    description: '更关注高频号码和历史规律，适合稳健型玩家',
    color: '#52c41a'
  },
  {
    value: 'balanced',
    label: '均衡策略',
    description: '综合考虑各种因素，兼顾热号和冷号，适合大多数玩家',
    color: '#1890ff'
  },
  {
    value: 'aggressive',
    label: '激进策略',
    description: '鼓励选择冷门号码和突破常规，适合冒险型玩家',
    color: '#ff4d4f'
  }
]

/**
 * 红球范围
 */
export const RED_BALL_RANGE = { min: 1, max: 33, count: 6 }

/**
 * 蓝球范围
 */
export const BLUE_BALL_RANGE = { min: 1, max: 16, count: 1 }
