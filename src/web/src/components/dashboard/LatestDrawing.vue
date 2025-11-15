<script setup lang="ts">
import { computed } from 'vue'
import BallDisplay from '@/components/common/BallDisplay.vue'
import type { SSQDrawing } from '@/types'

/**
 * 最新开奖展示组件
 * 显示最新一期双色球开奖信息
 */
interface Props {
  drawing?: SSQDrawing | null
  loading?: boolean
}

const props = withDefaults(defineProps<Props>(), {
  drawing: null,
  loading: false
})

// 格式化日期显示
const formattedDate = computed(() => {
  if (!props.drawing) return ''
  return props.drawing.draw_date
})
</script>

<template>
  <a-card title="最新开奖" :loading="loading" class="latest-drawing-card">
    <template v-if="drawing">
      <!-- 期号和日期 -->
      <div class="drawing-header">
        <div class="period-info">
          <span class="label">期号:</span>
          <span class="value">{{ drawing.period }}</span>
        </div>
        <div class="date-info">
          <span class="label">开奖日期:</span>
          <span class="value">{{ formattedDate }}</span>
        </div>
      </div>

      <!-- 开奖号码 -->
      <div class="balls-container">
        <div class="red-balls">
          <span class="balls-label">红球:</span>
          <div class="balls-group">
            <BallDisplay
              v-for="ball in drawing.red_balls"
              :key="`red-${ball}`"
              :number="ball"
              type="red"
              size="large"
              animated
            />
          </div>
        </div>

        <div class="blue-ball">
          <span class="balls-label">蓝球:</span>
          <div class="balls-group">
            <BallDisplay
              :number="drawing.blue_ball"
              type="blue"
              size="large"
              animated
            />
          </div>
        </div>
      </div>
    </template>

    <template v-else>
      <a-empty description="暂无开奖数据" />
    </template>
  </a-card>
</template>

<style scoped>
.latest-drawing-card {
  height: 100%;
}

.drawing-header {
  display: flex;
  justify-content: space-between;
  margin-bottom: 24px;
  padding-bottom: 16px;
  border-bottom: 1px solid #f0f0f0;
}

.period-info,
.date-info {
  display: flex;
  align-items: center;
  gap: 8px;
}

.label {
  color: #8c8c8c;
  font-size: 14px;
}

.value {
  color: #262626;
  font-size: 16px;
  font-weight: 600;
}

.balls-container {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.red-balls,
.blue-ball {
  display: flex;
  align-items: center;
  gap: 12px;
}

.balls-label {
  color: #595959;
  font-size: 14px;
  font-weight: 500;
  min-width: 48px;
}

.balls-group {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
}

/* 响应式布局 */
@media (max-width: 768px) {
  .drawing-header {
    flex-direction: column;
    gap: 12px;
  }

  .balls-group {
    gap: 6px;
  }
}
</style>
