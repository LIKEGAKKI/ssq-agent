<script setup lang="ts">
import { ref } from 'vue'
import dayjs, { type Dayjs } from 'dayjs'

/**
 * 筛选器的 Props 定义
 */
interface Props {
  loading?: boolean  // 是否正在加载
}

withDefaults(defineProps<Props>(), {
  loading: false
})

/**
 * Emit 事件定义
 */
interface Emits {
  (e: 'search', params: FilterParams): void   // 查询事件
  (e: 'reset'): void                          // 重置事件
  (e: 'update'): void                         // 手动更新数据事件
}

const emit = defineEmits<Emits>()

/**
 * 筛选参数类型
 */
export interface FilterParams {
  period?: string
  startDate?: string
  endDate?: string
}

// 筛选表单数据
const periodInput = ref<string>('')
const dateRange = ref<[Dayjs, Dayjs] | undefined>(undefined)

/**
 * 处理查询操作
 */
function handleSearch() {
  const params: FilterParams = {}

  // 期号筛选
  if (periodInput.value.trim()) {
    params.period = periodInput.value.trim()
  }

  // 日期范围筛选
  if (dateRange.value && dateRange.value.length === 2) {
    params.startDate = dateRange.value[0].format('YYYY-MM-DD')
    params.endDate = dateRange.value[1].format('YYYY-MM-DD')
  }

  emit('search', params)
}

/**
 * 处理重置操作
 */
function handleReset() {
  periodInput.value = ''
  dateRange.value = undefined
  emit('reset')
}

/**
 * 处理手动更新数据
 */
function handleUpdate() {
  emit('update')
}

/**
 * 禁用未来日期
 */
function disabledDate(current: Dayjs): boolean {
  return current && current > dayjs().endOf('day')
}

/**
 * 限制日期范围最多一年
 */
function onCalendarChange(dates: [Dayjs, Dayjs] | null) {
  if (dates && dates[0] && dates[1]) {
    const diff = dates[1].diff(dates[0], 'year', true)
    if (diff > 1) {
      // 如果超过一年,不允许选择
      dateRange.value = undefined
    }
  }
}

/**
 * 回车键触发查询
 */
function handlePressEnter() {
  handleSearch()
}
</script>

<template>
  <div class="data-filters">
    <a-form layout="inline" class="filter-form">
      <!-- 期号输入 -->
      <a-form-item label="期号">
        <a-input
          v-model:value="periodInput"
          placeholder="输入期号查询,如: 2025001"
          style="width: 200px"
          :disabled="loading"
          @press-enter="handlePressEnter"
        />
      </a-form-item>

      <!-- 日期范围选择 -->
      <a-form-item label="日期范围">
        <a-range-picker
          v-model:value="dateRange"
          :disabled="loading"
          :disabled-date="disabledDate"
          :format="'YYYY-MM-DD'"
          style="width: 240px"
          @calendar-change="onCalendarChange"
        />
      </a-form-item>

      <!-- 操作按钮组 -->
      <a-form-item>
        <a-space>
          <a-button
            type="primary"
            :loading="loading"
            @click="handleSearch"
          >
            查询
          </a-button>
          <a-button
            :disabled="loading"
            @click="handleReset"
          >
            重置
          </a-button>
          <a-button
            :loading="loading"
            @click="handleUpdate"
          >
            手动更新数据
          </a-button>
        </a-space>
      </a-form-item>
    </a-form>
  </div>
</template>

<style scoped>
.data-filters {
  padding: 16px;
  background-color: #ffffff;
  border-radius: 8px;
  box-shadow: 0 1px 2px 0 rgba(0, 0, 0, 0.05);
}

.filter-form {
  width: 100%;
}

/* 移动端响应式布局 */
@media (max-width: 768px) {
  .filter-form :deep(.ant-form-item) {
    width: 100%;
    margin-bottom: 16px;
  }

  .filter-form :deep(.ant-input),
  .filter-form :deep(.ant-picker) {
    width: 100% !important;
  }
}
</style>
