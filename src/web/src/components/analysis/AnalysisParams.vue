<script setup lang="ts">
/**
 * 分析参数选择组件
 * 提供期数选择和分析触发功能
 */

interface AnalysisParamsEmits {
  (e: 'analyze', params: { periodCount: number }): void
}

interface AnalysisParamsProps {
  loading?: boolean
}

defineProps<AnalysisParamsProps>()
const emit = defineEmits<AnalysisParamsEmits>()

// 期数选项
const periodOptions = [
  { label: '最近30期', value: 30 },
  { label: '最近50期', value: 50 },
  { label: '最近100期', value: 100 }
]

// 当前选中的期数
const selectedPeriod = ref<number>(50)

/**
 * 触发分析
 */
function handleAnalyze() {
  emit('analyze', { periodCount: selectedPeriod.value })
}
</script>

<template>
  <a-card class="analysis-params-card">
    <a-form layout="horizontal">
      <a-space :size="16">
        <a-form-item label="分析期数" style="margin-bottom: 0;">
          <a-select
            v-model:value="selectedPeriod"
            :options="periodOptions"
            :style="{ width: '160px' }"
          />
        </a-form-item>

        <a-button
          type="primary"
          :loading="loading"
          @click="handleAnalyze"
        >
          开始分析
        </a-button>
      </a-space>
    </a-form>
  </a-card>
</template>

<style scoped>
.analysis-params-card {
  margin-bottom: 24px;
}
</style>
