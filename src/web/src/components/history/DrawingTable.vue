<script setup lang="ts">
import { computed } from 'vue'
import type { SSQDrawing } from '@/types'
import type { TableColumnsType, TableProps } from 'ant-design-vue'
import BallDisplay from '@/components/common/BallDisplay.vue'

/**
 * Props 定义
 */
interface Props {
  dataSource: SSQDrawing[]     // 开奖数据列表
  loading?: boolean             // 加载状态
  total: number                 // 总记录数
  currentPage: number           // 当前页码
  pageSize: number              // 每页条数
}

const props = withDefaults(defineProps<Props>(), {
  loading: false,
  dataSource: () => [],
  total: 0,
  currentPage: 1,
  pageSize: 20
})

/**
 * Emit 事件定义
 */
interface Emits {
  (e: 'pageChange', page: number, pageSize: number): void  // 页码改变事件
}

const emit = defineEmits<Emits>()

/**
 * 表格列配置
 */
const columns: TableColumnsType<SSQDrawing> = [
  {
    title: '期号',
    dataIndex: 'period',
    key: 'period',
    width: 120,
    fixed: 'left',
    align: 'center'
  },
  {
    title: '开奖日期',
    dataIndex: 'draw_date',
    key: 'draw_date',
    width: 120,
    align: 'center'
  },
  {
    title: '红球',
    key: 'red_balls',
    width: 400,
    align: 'center'
  },
  {
    title: '蓝球',
    key: 'blue_ball',
    width: 100,
    align: 'center'
  }
]

/**
 * 分页配置
 */
const pagination = computed(() => ({
  current: props.currentPage,
  pageSize: props.pageSize,
  total: props.total,
  showTotal: (total: number) => `共 ${total} 条记录`,
  showSizeChanger: false,
  showQuickJumper: true,
  onChange: handlePageChange
}))

/**
 * 处理分页改变
 */
function handlePageChange(page: number, pageSize: number) {
  emit('pageChange', page, pageSize)
}

/**
 * 表格配置
 */
const tableProps: TableProps = {
  bordered: true,
  size: 'middle',
  rowKey: 'period'
}
</script>

<template>
  <div class="drawing-table">
    <a-table
      :columns="columns"
      :data-source="dataSource"
      :loading="loading"
      :pagination="pagination"
      v-bind="tableProps"
      :scroll="{ x: 800 }"
    >
      <!-- 红球自定义渲染 -->
      <template #bodyCell="{ column, record }">
        <template v-if="column.key === 'red_balls'">
          <div class="ball-container">
            <BallDisplay
              v-for="(ball, index) in record.red_balls"
              :key="index"
              type="red"
              :number="ball"
              size="small"
            />
          </div>
        </template>

        <!-- 蓝球自定义渲染 -->
        <template v-if="column.key === 'blue_ball'">
          <div class="ball-container">
            <BallDisplay
              type="blue"
              :number="record.blue_ball"
              size="small"
            />
          </div>
        </template>
      </template>

      <!-- 空状态 -->
      <template #emptyText>
        <a-empty description="暂无数据" />
      </template>
    </a-table>
  </div>
</template>

<style scoped>
.drawing-table {
  background-color: #ffffff;
  border-radius: 8px;
  padding: 16px;
  box-shadow: 0 1px 2px 0 rgba(0, 0, 0, 0.05);
}

.ball-container {
  display: flex;
  gap: 8px;
  justify-content: center;
  align-items: center;
  flex-wrap: wrap;
  padding: 8px 0;
}

/* 表格斑马纹样式 */
.drawing-table :deep(.ant-table-tbody > tr:nth-child(even)) {
  background-color: #fafafa;
}

.drawing-table :deep(.ant-table-tbody > tr:hover) {
  background-color: #f0f0f0 !important;
}

/* 分页器样式优化 */
.drawing-table :deep(.ant-pagination) {
  margin-top: 16px;
  text-align: right;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .drawing-table {
    padding: 8px;
  }

  .ball-container {
    gap: 4px;
    padding: 4px 0;
  }

  .drawing-table :deep(.ant-table) {
    font-size: 12px;
  }

  .drawing-table :deep(.ant-pagination) {
    text-align: center;
  }
}
</style>
