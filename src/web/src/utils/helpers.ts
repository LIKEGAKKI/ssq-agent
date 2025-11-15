/**
 * 格式化日期
 */
export function formatDate(date: string | Date, format = 'YYYY-MM-DD'): string {
  const d = typeof date === 'string' ? new Date(date) : date
  const year = d.getFullYear()
  const month = String(d.getMonth() + 1).padStart(2, '0')
  const day = String(d.getDate()).padStart(2, '0')

  return format.replace('YYYY', String(year)).replace('MM', month).replace('DD', day)
}

/**
 * 格式化号码（补零）
 */
export function formatNumber(num: number): string {
  return String(num).padStart(2, '0')
}

/**
 * 计算红球和值
 */
export function calculateSum(redBalls: number[]): number {
  return redBalls.reduce((sum, ball) => sum + ball, 0)
}

/**
 * 计算奇偶比
 */
export function calculateOddEvenRatio(redBalls: number[]): string {
  const oddCount = redBalls.filter(ball => ball % 2 === 1).length
  const evenCount = redBalls.length - oddCount
  return `${oddCount}:${evenCount}`
}
