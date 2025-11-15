import type { SSQDrawing } from '@/types'

/**
 * 走势图辅助函数
 */

/**
 * 计算和值
 */
export function calculateSum(drawing: SSQDrawing): number {
  return drawing.red_balls.reduce((sum, num) => sum + num, 0) + drawing.blue_ball
}

/**
 * 判断是否为质数
 */
export function isPrime(num: number): boolean {
  if (num < 2) return false
  for (let i = 2; i <= Math.sqrt(num); i++) {
    if (num % i === 0) return false
  }
  return true
}

/**
 * 计算质数个数
 */
export function countPrimes(drawing: SSQDrawing): number {
  return drawing.red_balls.filter(isPrime).length
}

/**
 * 计算区间比（1-11区:12-22区:23-33区）
 */
export function getZoneRatio(drawing: SSQDrawing): string {
  const zone1 = drawing.red_balls.filter(n => n >= 1 && n <= 11).length
  const zone2 = drawing.red_balls.filter(n => n >= 12 && n <= 22).length
  const zone3 = drawing.red_balls.filter(n => n >= 23 && n <= 33).length
  return `${zone1}:${zone2}:${zone3}`
}

/**
 * 计算奇偶比
 */
export function getOddEvenRatio(drawing: SSQDrawing): string {
  const oddCount = drawing.red_balls.filter(n => n % 2 === 1).length
  const evenCount = 6 - oddCount
  return `${oddCount}:${evenCount}`
}

/**
 * 检查号码是否在开奖号码中
 */
export function isNumberDrawn(num: number, drawing: SSQDrawing, isBlueBall: boolean = false): boolean {
  if (isBlueBall) {
    return drawing.blue_ball === num
  }
  return drawing.red_balls.includes(num)
}
