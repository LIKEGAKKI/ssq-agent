<script setup lang="ts">
import { ref, computed } from 'vue'
import { RocketOutlined } from '@ant-design/icons-vue'
import type { PredictionStrategy } from '@/types'

/**
 * PredictionForm 组件 Props
 */
interface Props {
  strategy: PredictionStrategy
  loading?: boolean
}

/**
 * PredictionForm 组件 Emits
 */
interface Emits {
  (e: 'submit', count: number): void
}

const props = withDefaults(defineProps<Props>(), {
  loading: false
})

const emit = defineEmits<Emits>()

// 预测数量
const predictionCount = ref<number>(5)

/**
 * 策略名称映射
 */
const strategyNames: Record<PredictionStrategy, string> = {
  conservative: '保守策略',
  balanced: '平衡策略',
  aggressive: '激进策略'
}

/**
 * 当前策略名称
 */
const currentStrategyName = computed(() => {
  return strategyNames[props.strategy]
})

/**
 * 表单是否有效
 */
const isFormValid = computed(() => {
  return predictionCount.value >= 1 && predictionCount.value <= 20
})

/**
 * 提交按钮是否禁用
 */
const isSubmitDisabled = computed(() => {
  return !isFormValid.value || props.loading
})

/**
 * 提交预测
 */
function handleSubmit() {
  if (isFormValid.value && !props.loading) {
    emit('submit', predictionCount.value)
  }
}
</script>

<template>
  <div class="prediction-form">
    <h3 class="form-title">预测设置</h3>

    <!-- 当前策略显示 -->
    <div class="form-item">
      <label class="form-label">当前策略</label>
      <div class="strategy-display">
        {{ currentStrategyName }}
      </div>
    </div>

    <!-- 预测数量输入 -->
    <div class="form-item">
      <label class="form-label">预测数量</label>
      <a-input-number
        v-model:value="predictionCount"
        :min="1"
        :max="20"
        :disabled="loading"
        placeholder="请输入预测数量"
        class="count-input"
      />
      <span class="form-hint">范围: 1-20 注</span>
    </div>

    <!-- 提交按钮 -->
    <a-button
      type="primary"
      size="large"
      block
      :loading="loading"
      :disabled="isSubmitDisabled"
      @click="handleSubmit"
      class="submit-button"
    >
      <template #icon>
        <RocketOutlined />
      </template>
      {{ loading ? '预测中...' : '开始预测' }}
    </a-button>
  </div>
</template>

<style scoped>
.prediction-form {
  width: 100%;
  padding: 24px;
  background-color: #ffffff;
  border-radius: 8px;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
}

.form-title {
  font-size: 16px;
  font-weight: 600;
  margin: 0 0 20px 0;
  color: #374151;
}

.form-item {
  margin-bottom: 20px;
}

.form-item:last-of-type {
  margin-bottom: 24px;
}

.form-label {
  display: block;
  font-size: 14px;
  font-weight: 500;
  margin-bottom: 8px;
  color: #4b5563;
}

.strategy-display {
  padding: 10px 16px;
  background-color: #f3f4f6;
  border-radius: 6px;
  font-size: 14px;
  font-weight: 500;
  color: #1f2937;
}

.count-input {
  width: 100%;
}

.form-hint {
  display: block;
  margin-top: 6px;
  font-size: 12px;
  color: #9ca3af;
}

.submit-button {
  height: 44px;
  font-size: 16px;
  font-weight: 600;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .prediction-form {
    padding: 16px;
  }

  .form-title {
    font-size: 14px;
    margin-bottom: 16px;
  }

  .form-label {
    font-size: 13px;
  }

  .strategy-display {
    font-size: 13px;
    padding: 8px 12px;
  }

  .submit-button {
    height: 40px;
    font-size: 14px;
  }
}
</style>
