<script setup lang="ts">
import type { StatCardProps } from '@/types'

interface Props {
  title: string
  value: string | number
  color?: string
}

const props = withDefaults(defineProps<Props>(), {
  color: '#1890ff'
})

/**
 * 颜色映射
 */
const colorMap: Record<string, string> = {
  blue: '#1890ff',
  green: '#52c41a',
  orange: '#fa8c16',
  purple: '#722ed1',
  red: '#f5222d'
}

const bgColor = computed(() => colorMap[props.color] || props.color)
</script>

<template>
  <a-card :bordered="false" class="stat-card">
    <div class="stat-content">
      <div class="stat-info">
        <p class="stat-title">{{ title }}</p>
        <h2 class="stat-value">{{ value }}</h2>
      </div>
      <div class="stat-icon" :style="{ backgroundColor: bgColor }">
        <slot name="icon" />
      </div>
    </div>
  </a-card>
</template>

<style scoped>
.stat-card {
  background: #fff;
  border-radius: 8px;
  overflow: hidden;
}

.stat-content {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.stat-info {
  flex: 1;
}

.stat-title {
  font-size: 14px;
  color: #666;
  margin: 0 0 8px 0;
}

.stat-value {
  font-size: 28px;
  font-weight: 600;
  color: #333;
  margin: 0;
}

.stat-icon {
  width: 56px;
  height: 56px;
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 28px;
  color: #fff;
  opacity: 0.9;
}
</style>
