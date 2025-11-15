<script setup lang="ts">
/**
 * 频率分析图表组件
 * 展示红球和蓝球的出现频率分布
 */
import VChart from 'vue-echarts'
import { use } from 'echarts/core'
import { CanvasRenderer } from 'echarts/renderers'
import { BarChart } from 'echarts/charts'
import {
  TitleComponent,
  TooltipComponent,
  GridComponent
} from 'echarts/components'
import type { EChartsOption } from 'echarts'
import type { FrequencyAnalysis } from '@/types'

// 注册 ECharts 组件
use([
  CanvasRenderer,
  BarChart,
  TitleComponent,
  TooltipComponent,
  GridComponent
])

interface FrequencyChartProps {
  data?: FrequencyAnalysis
  loading?: boolean
}

const props = defineProps<FrequencyChartProps>()

// 当前激活的标签页 (red: 红球, blue: 蓝球)
const activeTab = ref<'red' | 'blue'>('red')

/**
 * 红球频率图表配置
 */
const redBallChartOption = computed<EChartsOption>(() => {
  if (!props.data?.red_ball_frequency) {
    return {}
  }

  const sortedData = [...props.data.red_ball_frequency].sort((a, b) => a.ball - b.ball)
  const xData = sortedData.map(item => item.ball.toString())
  const yData = sortedData.map(item => item.count)

  return {
    title: {
      text: '红球频率分析',
      left: 'center',
      textStyle: {
        fontSize: 16,
        fontWeight: 'bold'
      }
    },
    tooltip: {
      trigger: 'axis',
      formatter: (params: unknown) => {
        const p = params as Array<{ name: string; value: number; seriesName: string }>
        if (p && p.length > 0) {
          return `号码 ${p[0].name}<br/>${p[0].seriesName}: ${p[0].value} 次`
        }
        return ''
      }
    },
    grid: {
      left: '3%',
      right: '4%',
      bottom: '3%',
      containLabel: true
    },
    xAxis: {
      type: 'category',
      data: xData,
      name: '球号',
      nameLocation: 'middle',
      nameGap: 25
    },
    yAxis: {
      type: 'value',
      name: '出现次数'
    },
    series: [
      {
        name: '出现次数',
        type: 'bar',
        data: yData,
        itemStyle: {
          color: {
            type: 'linear',
            x: 0,
            y: 0,
            x2: 0,
            y2: 1,
            colorStops: [
              { offset: 0, color: '#ef4444' },
              { offset: 1, color: '#dc2626' }
            ]
          }
        },
        barWidth: '60%'
      }
    ]
  }
})

/**
 * 蓝球频率图表配置
 */
const blueBallChartOption = computed<EChartsOption>(() => {
  if (!props.data?.blue_ball_frequency) {
    return {}
  }

  const sortedData = [...props.data.blue_ball_frequency].sort((a, b) => a.ball - b.ball)
  const xData = sortedData.map(item => item.ball.toString())
  const yData = sortedData.map(item => item.count)

  return {
    title: {
      text: '蓝球频率分析',
      left: 'center',
      textStyle: {
        fontSize: 16,
        fontWeight: 'bold'
      }
    },
    tooltip: {
      trigger: 'axis',
      formatter: (params: unknown) => {
        const p = params as Array<{ name: string; value: number; seriesName: string }>
        if (p && p.length > 0) {
          return `号码 ${p[0].name}<br/>${p[0].seriesName}: ${p[0].value} 次`
        }
        return ''
      }
    },
    grid: {
      left: '3%',
      right: '4%',
      bottom: '3%',
      containLabel: true
    },
    xAxis: {
      type: 'category',
      data: xData,
      name: '球号',
      nameLocation: 'middle',
      nameGap: 25
    },
    yAxis: {
      type: 'value',
      name: '出现次数'
    },
    series: [
      {
        name: '出现次数',
        type: 'bar',
        data: yData,
        itemStyle: {
          color: {
            type: 'linear',
            x: 0,
            y: 0,
            x2: 0,
            y2: 1,
            colorStops: [
              { offset: 0, color: '#3b82f6' },
              { offset: 1, color: '#1d4ed8' }
            ]
          }
        },
        barWidth: '60%'
      }
    ]
  }
})

/**
 * 当前显示的图表配置
 */
const currentChartOption = computed(() => {
  return activeTab.value === 'red' ? redBallChartOption.value : blueBallChartOption.value
})
</script>

<template>
  <a-card title="频率分析" :loading="loading">
    <a-tabs v-model:activeKey="activeTab">
      <a-tab-pane key="red" tab="红球频率" />
      <a-tab-pane key="blue" tab="蓝球频率" />
    </a-tabs>

    <div class="chart-container">
      <v-chart
        v-if="data"
        :option="currentChartOption"
        :autoresize="true"
        class="chart"
      />
      <a-empty
        v-else
        description="暂无数据"
        class="empty-state"
      />
    </div>
  </a-card>
</template>

<style scoped>
.chart-container {
  margin-top: 16px;
}

.chart {
  height: 350px;
  width: 100%;
}

.empty-state {
  height: 350px;
  display: flex;
  align-items: center;
  justify-content: center;
}
</style>
