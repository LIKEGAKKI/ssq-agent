<script setup lang="ts">
/**
 * 奇偶比分析图表组件
 * 使用饼图展示红球奇偶分布
 */
import VChart from 'vue-echarts'
import { use } from 'echarts/core'
import { CanvasRenderer } from 'echarts/renderers'
import { PieChart } from 'echarts/charts'
import {
  TitleComponent,
  TooltipComponent,
  LegendComponent
} from 'echarts/components'
import type { EChartsOption } from 'echarts'
import type { OddEvenAnalysis } from '@/types'

// 注册 ECharts 组件
use([
  CanvasRenderer,
  PieChart,
  TitleComponent,
  TooltipComponent,
  LegendComponent
])

interface OddEvenChartProps {
  data?: OddEvenAnalysis
  loading?: boolean
}

const props = defineProps<OddEvenChartProps>()

/**
 * 饼图配置
 */
const chartOption = computed<EChartsOption>(() => {
  if (!props.data?.ratio_distribution || props.data.ratio_distribution.length === 0) {
    return {}
  }

  // 计算总的奇数和偶数出现次数
  let totalOdd = 0
  let totalEven = 0

  props.data.ratio_distribution.forEach(item => {
    // 解析奇偶比例，如 "3:3" -> [3, 3]
    const [odd, even] = item.ratio.split(':').map(Number)
    totalOdd += odd * item.count
    totalEven += even * item.count
  })

  const total = totalOdd + totalEven
  const oddPercentage = total > 0 ? ((totalOdd / total) * 100).toFixed(1) : '0.0'
  const evenPercentage = total > 0 ? ((totalEven / total) * 100).toFixed(1) : '0.0'

  return {
    title: {
      text: '红球奇偶比',
      left: 'center',
      textStyle: {
        fontSize: 16,
        fontWeight: 'bold'
      }
    },
    tooltip: {
      trigger: 'item',
      formatter: (params: unknown) => {
        const p = params as { name: string; value: number; percent: number }
        if (p) {
          return `${p.name}<br/>数量: ${p.value}<br/>占比: ${p.percent}%`
        }
        return ''
      }
    },
    legend: {
      bottom: 10,
      left: 'center'
    },
    series: [
      {
        type: 'pie',
        radius: ['40%', '70%'],
        avoidLabelOverlap: false,
        itemStyle: {
          borderRadius: 10,
          borderColor: '#fff',
          borderWidth: 2
        },
        label: {
          show: true,
          formatter: (params: unknown) => {
            const p = params as { name: string; percent: number }
            if (p) {
              return `${p.name}\n${p.percent}%`
            }
            return ''
          }
        },
        emphasis: {
          label: {
            show: true,
            fontSize: 16,
            fontWeight: 'bold'
          }
        },
        data: [
          {
            value: totalOdd,
            name: '奇数',
            itemStyle: { color: '#3b82f6' }
          },
          {
            value: totalEven,
            name: '偶数',
            itemStyle: { color: '#10b981' }
          }
        ]
      }
    ]
  }
})

/**
 * 统计信息
 */
const statistics = computed(() => {
  if (!props.data) {
    return {
      avgOdd: 0,
      avgEven: 0,
      mostCommonRatio: '-',
      recommendation: '暂无数据'
    }
  }

  return {
    avgOdd: props.data.avg_odd_count.toFixed(1),
    avgEven: props.data.avg_even_count.toFixed(1),
    mostCommonRatio: props.data.most_common_ratio,
    recommendation: props.data.recommendation
  }
})
</script>

<template>
  <a-card title="奇偶比分析" :loading="loading">
    <div class="chart-container">
      <v-chart
        v-if="data"
        :option="chartOption"
        :autoresize="true"
        class="chart"
      />
      <a-empty
        v-else
        description="暂无数据"
        class="empty-state"
      />
    </div>

    <!-- 统计信息 -->
    <div v-if="data" class="statistics">
      <a-descriptions :column="2" size="small" bordered>
        <a-descriptions-item label="平均奇数">
          {{ statistics.avgOdd }}
        </a-descriptions-item>
        <a-descriptions-item label="平均偶数">
          {{ statistics.avgEven }}
        </a-descriptions-item>
        <a-descriptions-item label="最常见比例" :span="2">
          {{ statistics.mostCommonRatio }}
        </a-descriptions-item>
        <a-descriptions-item label="推荐" :span="2">
          {{ statistics.recommendation }}
        </a-descriptions-item>
      </a-descriptions>
    </div>
  </a-card>
</template>

<style scoped>
.chart-container {
  margin-bottom: 16px;
}

.chart {
  height: 300px;
  width: 100%;
}

.empty-state {
  height: 300px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.statistics {
  margin-top: 16px;
}
</style>
