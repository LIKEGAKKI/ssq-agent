<script setup lang="ts">
import { DeleteOutlined } from '@ant-design/icons-vue'
import ResultCard from './ResultCard.vue'
import type { PredictionResult } from '@/types'

/**
 * ResultDisplay 组件 Props
 */
interface Props {
  results: PredictionResult[]
}

/**
 * ResultDisplay 组件 Emits
 */
interface Emits {
  (e: 'clear'): void
}

const props = defineProps<Props>()
const emit = defineEmits<Emits>()

/**
 * 清空结果
 */
function handleClear() {
  emit('clear')
}
</script>

<template>
  <div class="result-display">
    <div class="display-header">
      <h3 class="display-title">预测结果</h3>
      <a-button
        v-if="results.length > 0"
        danger
        size="small"
        @click="handleClear"
      >
        <template #icon>
          <DeleteOutlined />
        </template>
        清空结果
      </a-button>
    </div>

    <!-- 空状态 -->
    <div v-if="results.length === 0" class="empty-state">
      <div class="empty-icon">📊</div>
      <p class="empty-text">暂无预测结果</p>
      <p class="empty-hint">请在左侧选择策略并开始预测</p>
    </div>

    <!-- 预测结果列表 -->
    <div v-else class="results-list">
      <ResultCard
        v-for="(result, index) in results"
        :key="result.prediction_id"
        :result="result"
        :index="index"
      />
    </div>
  </div>
</template>

<style scoped>
.result-display {
  width: 100%;
}

.display-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
}

.display-title {
  font-size: 16px;
  font-weight: 600;
  margin: 0;
  color: #374151;
}

/* 空状态样式 */
.empty-state {
  text-align: center;
  padding: 60px 20px;
  background-color: #f9fafb;
  border-radius: 8px;
}

.empty-icon {
  font-size: 48px;
  margin-bottom: 16px;
}

.empty-text {
  font-size: 16px;
  font-weight: 500;
  color: #6b7280;
  margin: 0 0 8px 0;
}

.empty-hint {
  font-size: 14px;
  color: #9ca3af;
  margin: 0;
}

/* 结果列表 */
.results-list {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .display-title {
    font-size: 14px;
  }

  .empty-state {
    padding: 40px 16px;
  }

  .empty-icon {
    font-size: 36px;
  }

  .empty-text {
    font-size: 14px;
  }

  .results-list {
    gap: 12px;
  }
}
</style>
