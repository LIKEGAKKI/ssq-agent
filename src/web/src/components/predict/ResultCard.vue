<script setup lang="ts">
import { ref } from 'vue'
import { message } from 'ant-design-vue'
import { CopyOutlined, DownOutlined, UpOutlined } from '@ant-design/icons-vue'
import BallDisplay from '@/components/common/BallDisplay.vue'
import type { PredictionResult } from '@/types'

/**
 * ResultCard 组件 Props
 */
interface Props {
  result: PredictionResult
  index: number
}

const props = defineProps<Props>()

// 是否展开推理说明
const isExpanded = ref(false)

/**
 * 复制号码到剪贴板
 */
async function copyNumbers() {
  const redBalls = props.result.red_balls.map(n => String(n).padStart(2, '0')).join(' ')
  const blueBall = String(props.result.blue_ball).padStart(2, '0')
  const text = `红球: ${redBalls} | 蓝球: ${blueBall}`

  try {
    await navigator.clipboard.writeText(text)
    message.success('号码已复制到剪贴板')
  } catch (error) {
    message.error('复制失败，请手动复制')
  }
}

/**
 * 切换推理说明展开状态
 */
function toggleExpand() {
  isExpanded.value = !isExpanded.value
}
</script>

<template>
  <a-card class="result-card">
    <!-- 卡片头部 -->
    <div class="card-header">
      <span class="result-number">第 {{ index + 1 }} 注</span>
      <a-button type="text" size="small" @click="copyNumbers">
        <template #icon>
          <CopyOutlined />
        </template>
        复制
      </a-button>
    </div>

    <!-- 号码展示 -->
    <div class="numbers-container">
      <div class="balls-group">
        <span class="balls-label">红球</span>
        <div class="balls-list">
          <BallDisplay
            v-for="ball in result.red_balls"
            :key="`red-${ball}`"
            type="red"
            :number="ball"
            size="medium"
          />
        </div>
      </div>

      <div class="balls-group">
        <span class="balls-label">蓝球</span>
        <div class="balls-list">
          <BallDisplay
            type="blue"
            :number="result.blue_ball"
            size="medium"
          />
        </div>
      </div>
    </div>

    <!-- 置信度 -->
    <div v-if="result.confidence" class="confidence-section">
      <span class="confidence-label">置信度:</span>
      <a-progress
        :percent="Math.round(result.confidence * 100)"
        :show-info="true"
        :stroke-color="{ '0%': '#3b82f6', '100%': '#8b5cf6' }"
      />
    </div>

    <!-- 预测理由 -->
    <div v-if="result.reasoning" class="reasoning-section">
      <div class="reasoning-header" @click="toggleExpand">
        <span class="reasoning-title">预测理由</span>
        <component :is="isExpanded ? UpOutlined : DownOutlined" />
      </div>
      <div v-show="isExpanded" class="reasoning-content">
        {{ result.reasoning }}
      </div>
    </div>
  </a-card>
</template>

<style scoped>
.result-card {
  border-radius: 8px;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
  transition: all 0.3s ease;
}

.result-card:hover {
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
}

.result-number {
  font-size: 14px;
  font-weight: 600;
  color: #1f2937;
}

.numbers-container {
  display: flex;
  flex-direction: column;
  gap: 16px;
  margin-bottom: 16px;
}

.balls-group {
  display: flex;
  align-items: center;
  gap: 12px;
}

.balls-label {
  font-size: 14px;
  font-weight: 500;
  color: #6b7280;
  min-width: 48px;
}

.balls-list {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
}

.confidence-section {
  margin-bottom: 16px;
}

.confidence-label {
  display: inline-block;
  font-size: 13px;
  font-weight: 500;
  color: #6b7280;
  margin-bottom: 8px;
}

.reasoning-section {
  border-top: 1px solid #e5e7eb;
  padding-top: 12px;
}

.reasoning-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  cursor: pointer;
  padding: 8px 0;
  user-select: none;
}

.reasoning-header:hover {
  opacity: 0.8;
}

.reasoning-title {
  font-size: 13px;
  font-weight: 500;
  color: #6b7280;
}

.reasoning-content {
  padding: 12px;
  background-color: #f9fafb;
  border-radius: 6px;
  font-size: 13px;
  line-height: 1.6;
  color: #4b5563;
  margin-top: 8px;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .balls-group {
    flex-direction: column;
    align-items: flex-start;
    gap: 8px;
  }

  .balls-label {
    min-width: auto;
  }
}
</style>
