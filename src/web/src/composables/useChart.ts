import type { EChartsOption } from 'echarts'

/**
 * ECharts 通用配置封装
 */
export function useChart() {
  /**
   * 获取通用配置
   */
  function getCommonOption(): EChartsOption {
    return {
      grid: {
        left: '3%',
        right: '4%',
        bottom: '3%',
        containLabel: true
      },
      tooltip: {
        trigger: 'axis',
        axisPointer: {
          type: 'shadow'
        }
      }
    }
  }

  /**
   * 获取柱状图配置
   */
  function getBarChartOption(data: number[], categories: string[]): EChartsOption {
    return {
      ...getCommonOption(),
      xAxis: {
        type: 'category',
        data: categories
      },
      yAxis: {
        type: 'value'
      },
      series: [
        {
          type: 'bar',
          data,
          itemStyle: {
            color: '#1890ff'
          }
        }
      ]
    }
  }

  /**
   * 获取饼图配置
   */
  function getPieChartOption(data: Array<{ name: string; value: number }>): EChartsOption {
    return {
      tooltip: {
        trigger: 'item',
        formatter: '{a} <br/>{b}: {c} ({d}%)'
      },
      legend: {
        orient: 'vertical',
        left: 'left'
      },
      series: [
        {
          name: '占比',
          type: 'pie',
          radius: '50%',
          data,
          emphasis: {
            itemStyle: {
              shadowBlur: 10,
              shadowOffsetX: 0,
              shadowColor: 'rgba(0, 0, 0, 0.5)'
            }
          }
        }
      ]
    }
  }

  return {
    getCommonOption,
    getBarChartOption,
    getPieChartOption
  }
}
