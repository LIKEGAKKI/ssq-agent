<script setup lang="ts">
import { computed } from 'vue'
import { FullscreenOutlined, FullscreenExitOutlined } from '@ant-design/icons-vue'
import type { SSQDrawing } from '@/types'
import {
  calculateSum,
  countPrimes,
  getZoneRatio,
  getOddEvenRatio,
  isNumberDrawn
} from '@/utils/trendHelpers'
import { useFullscreen } from '@/composables/useFullscreen'

/**
 * 走势图组件 Props
 */
interface Props {
  data?: SSQDrawing[]
  loading?: boolean
}

const props = withDefaults(defineProps<Props>(), {
  data: () => [],
  loading: false
})

/**
 * 显示的期数
 */
const displayData = computed(() => {
  return props.data.slice(0, 20) // 只显示最近20期
})

/**
 * 全屏功能
 */
const { elementRef: cardRef, isFullscreen, toggleFullscreen } = useFullscreen()
</script>

<template>
  <a-card
    ref="cardRef"
    title="号码走势图"
    :loading="loading"
    class="trend-chart-card"
    :class="{ 'fullscreen-card': isFullscreen }"
  >
    <template #extra>
      <a-button
        type="text"
        @click="toggleFullscreen"
        class="fullscreen-btn"
      >
        <template #icon>
          <FullscreenExitOutlined v-if="isFullscreen" />
          <FullscreenOutlined v-else />
        </template>
        {{ isFullscreen ? '退出全屏' : '全屏显示' }}
      </a-button>
    </template>

    <div class="trend-table-wrapper">
      <table class="trend-table">
        <thead>
          <tr>
            <th rowspan="2" class="period-col">期号</th>
            <th colspan="11" class="zone-header">一区</th>
            <th colspan="11" class="zone-header">二区</th>
            <th colspan="11" class="zone-header">三区</th>
            <th colspan="16" class="zone-header blue-zone">蓝球</th>
            <th rowspan="2" class="stat-col">和值</th>
            <th rowspan="2" class="stat-col">质数</th>
            <th rowspan="2" class="stat-col">区间比</th>
            <th rowspan="2" class="stat-col">奇偶比</th>
          </tr>
          <tr>
            <!-- 一区：01-11 -->
            <th v-for="n in 11" :key="`zone1-${n}`" class="num-header">{{ String(n).padStart(2, '0') }}</th>
            <!-- 二区：12-22 -->
            <th v-for="n in 11" :key="`zone2-${n}`" class="num-header">{{ String(n + 11).padStart(2, '0') }}</th>
            <!-- 三区：23-33 -->
            <th v-for="n in 11" :key="`zone3-${n}`" class="num-header">{{ String(n + 22).padStart(2, '0') }}</th>
            <!-- 蓝球：01-16 -->
            <th v-for="n in 16" :key="`blue-${n}`" class="num-header blue">{{ String(n).padStart(2, '0') }}</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="drawing in displayData" :key="drawing.period" class="data-row">
            <!-- 期号 -->
            <td class="period-cell">{{ drawing.period }}</td>

            <!-- 一区红球：01-11 -->
            <td v-for="n in 11" :key="`r1-${drawing.period}-${n}`" class="num-cell">
              <span v-if="isNumberDrawn(n, drawing)" class="ball red-ball">{{ String(n).padStart(2, '0') }}</span>
              <span v-else class="miss-num">{{ n }}</span>
            </td>

            <!-- 二区红球：12-22 -->
            <td v-for="n in 11" :key="`r2-${drawing.period}-${n}`" class="num-cell">
              <span v-if="isNumberDrawn(n + 11, drawing)" class="ball red-ball">{{ String(n + 11).padStart(2, '0') }}</span>
              <span v-else class="miss-num">{{ n + 11 }}</span>
            </td>

            <!-- 三区红球：23-33 -->
            <td v-for="n in 11" :key="`r3-${drawing.period}-${n}`" class="num-cell">
              <span v-if="isNumberDrawn(n + 22, drawing)" class="ball red-ball">{{ String(n + 22).padStart(2, '0') }}</span>
              <span v-else class="miss-num">{{ n + 22 }}</span>
            </td>

            <!-- 蓝球：01-16 -->
            <td v-for="n in 16" :key="`b-${drawing.period}-${n}`" class="num-cell blue-cell">
              <span v-if="isNumberDrawn(n, drawing, true)" class="ball blue-ball">{{ String(n).padStart(2, '0') }}</span>
              <span v-else class="miss-num blue">{{ n }}</span>
            </td>

            <!-- 统计数据 -->
            <td class="stat-cell">{{ calculateSum(drawing) }}</td>
            <td class="stat-cell">{{ countPrimes(drawing) }}</td>
            <td class="stat-cell">{{ getZoneRatio(drawing) }}</td>
            <td class="stat-cell">{{ getOddEvenRatio(drawing) }}</td>
          </tr>
        </tbody>
      </table>
    </div>

    <!-- 空状态 -->
    <a-empty v-if="!loading && displayData.length === 0" description="暂无数据" />
  </a-card>
</template>

<style scoped>
.trend-chart-card {
  height: 100%;
}

.fullscreen-btn {
  display: flex;
  align-items: center;
  gap: 4px;
}

/* 全屏状态下的卡片样式 */
.fullscreen-card {
  background: #fff;
  padding: 16px;
}

.fullscreen-card .trend-table-wrapper {
  max-height: calc(100vh - 150px);
  overflow-x: auto;
  overflow-y: auto;
}

.trend-table-wrapper {
  overflow-x: auto;
  overflow-y: auto;
  max-height: 600px;
}

.trend-table {
  width: 100%;
  border-collapse: collapse;
  font-size: 12px;
  min-width: 1800px;
}

/* 表头样式 */
.trend-table thead th {
  background-color: #f5f5f5;
  border: 1px solid #e0e0e0;
  padding: 8px 4px;
  text-align: center;
  font-weight: 600;
  position: sticky;
  top: 0;
  z-index: 10;
}

.zone-header {
  background-color: #fef0f0;
  color: #dc2626;
  font-size: 13px;
  font-weight: 700;
}

.zone-header.blue-zone {
  background-color: #eff6ff;
  color: #2563eb;
}

.period-col,
.stat-col {
  background-color: #fafafa;
  min-width: 80px;
  font-weight: 600;
}

.num-header {
  min-width: 32px;
  font-size: 11px;
  color: #666;
}
.num-header.blue {
  color: #2563eb;
}

/* 表格主体 */
.trend-table tbody tr {
  border-bottom: 1px solid #f0f0f0;
}
.trend-table tbody tr:hover {
  background-color: #fafafa;
}

.data-row td {
  border: 1px solid #f0f0f0;
  padding: 6px 4px;
  text-align: center;
}

.period-cell {
  font-weight: 600;
  color: #262626;
  background-color: #fafafa;
  font-size: 13px;
}
.num-cell {
  min-width: 32px;
  height: 32px;
  vertical-align: middle;
}
.num-cell.blue-cell {
  background-color: #f8fafc;
}

/* 球号样式 */
.ball {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 24px;
  height: 24px;
  border-radius: 50%;
  color: white;
  font-weight: 700;
  font-size: 11px;
}

.red-ball {
  background: linear-gradient(135deg, #f43f5e 0%, #dc2626 100%);
  box-shadow: 0 2px 4px rgba(220, 38, 38, 0.3);
}

.blue-ball {
  background: linear-gradient(135deg, #60a5fa 0%, #2563eb 100%);
  box-shadow: 0 2px 4px rgba(37, 99, 235, 0.3);
}

/* 遗漏号码样式 */
.miss-num {
  display: inline-block;
  font-size: 10px;
  color: #bbb;
}

.miss-num.blue {
  color: #93c5fd;
}

/* 统计列样式 */
.stat-cell {
  font-weight: 600;
  color: #595959;
  background-color: #fafafa;
  min-width: 60px;
}

/* 响应式 */
@media (max-width: 768px) {
  .trend-table {
    font-size: 10px;
  }

  .ball {
    width: 20px;
    height: 20px;
    font-size: 9px;
  }

  .num-header {
    font-size: 9px;
  }

  .zone-header {
    font-size: 11px;
  }
}
</style>
