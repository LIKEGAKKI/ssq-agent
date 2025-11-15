<script setup lang="ts">
import { computed } from 'vue'
import {
  SafetyOutlined,
  ThunderboltOutlined,
  FireOutlined
} from '@ant-design/icons-vue'
import type { PredictionStrategy } from '@/types'

/**
 * StrategySelector 组件 Props
 */
interface Props {
  modelValue: PredictionStrategy
}

/**
 * StrategySelector 组件 Emits
 */
interface Emits {
  (e: 'update:modelValue', value: PredictionStrategy): void
}

const props = defineProps<Props>()
const emit = defineEmits<Emits>()

/**
 * 策略配置
 */
const strategies = [
  {
    key: 'conservative' as PredictionStrategy,
    name: '保守策略',
    description: '基于历史高频号码，稳健策略',
    icon: SafetyOutlined,
    colorClass: 'strategy-conservative',
    bgColor: '#f0fdf4',
    borderColor: '#22c55e',
    hoverBg: '#dcfce7'
  },
  {
    key: 'balanced' as PredictionStrategy,
    name: '平衡策略',
    description: '综合多种分析方法，均衡选号',
    icon: ThunderboltOutlined,
    colorClass: 'strategy-balanced',
    bgColor: '#eff6ff',
    borderColor: '#3b82f6',
    hoverBg: '#dbeafe'
  },
  {
    key: 'aggressive' as PredictionStrategy,
    name: '激进策略',
    description: '关注冷门号码组合，追求高回报',
    icon: FireOutlined,
    colorClass: 'strategy-aggressive',
    bgColor: '#fff7ed',
    borderColor: '#f97316',
    hoverBg: '#ffedd5'
  }
]

/**
 * 选择策略
 */
function selectStrategy(strategy: PredictionStrategy) {
  emit('update:modelValue', strategy)
}

/**
 * 判断是否选中
 */
function isSelected(strategy: PredictionStrategy) {
  return props.modelValue === strategy
}
</script>

<template>
  <div class="strategy-selector">
    <h3 class="selector-title">选择预测策略</h3>
    <div class="strategies-container">
      <div
        v-for="strategy in strategies"
        :key="strategy.key"
        class="strategy-card"
        :class="[strategy.colorClass, { 'selected': isSelected(strategy.key) }]"
        @click="selectStrategy(strategy.key)"
      >
        <div class="card-icon">
          <component :is="strategy.icon" />
        </div>
        <div class="card-content">
          <h4 class="card-title">{{ strategy.name }}</h4>
          <p class="card-description">{{ strategy.description }}</p>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.strategy-selector {
  width: 100%;
}

.selector-title {
  font-size: 16px;
  font-weight: 600;
  margin-bottom: 16px;
  color: #374151;
}

.strategies-container {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.strategy-card {
  display: flex;
  align-items: center;
  padding: 16px;
  border-radius: 8px;
  border: 2px solid transparent;
  cursor: pointer;
  transition: all 0.3s ease;
}

.strategy-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
}

.strategy-conservative {
  background-color: #f0fdf4;
}

.strategy-conservative:hover {
  background-color: #dcfce7;
}

.strategy-conservative.selected {
  border-color: #22c55e;
  box-shadow: 0 0 0 3px rgba(34, 197, 94, 0.1);
}

.strategy-balanced {
  background-color: #eff6ff;
}

.strategy-balanced:hover {
  background-color: #dbeafe;
}

.strategy-balanced.selected {
  border-color: #3b82f6;
  box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.1);
}

.strategy-aggressive {
  background-color: #fff7ed;
}

.strategy-aggressive:hover {
  background-color: #ffedd5;
}

.strategy-aggressive.selected {
  border-color: #f97316;
  box-shadow: 0 0 0 3px rgba(249, 115, 22, 0.1);
}

.card-icon {
  font-size: 32px;
  margin-right: 16px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.strategy-conservative .card-icon {
  color: #22c55e;
}

.strategy-balanced .card-icon {
  color: #3b82f6;
}

.strategy-aggressive .card-icon {
  color: #f97316;
}

.card-content {
  flex: 1;
}

.card-title {
  font-size: 16px;
  font-weight: 600;
  margin: 0 0 4px 0;
  color: #111827;
}

.card-description {
  font-size: 14px;
  margin: 0;
  color: #6b7280;
  line-height: 1.5;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .selector-title {
    font-size: 14px;
  }

  .strategy-card {
    padding: 12px;
  }

  .card-icon {
    font-size: 24px;
    margin-right: 12px;
  }

  .card-title {
    font-size: 14px;
  }

  .card-description {
    font-size: 12px;
  }
}
</style>
