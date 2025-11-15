<script setup lang="ts">
interface Props {
  description?: string
  imageUrl?: string
}

const props = withDefaults(defineProps<Props>(), {
  description: '暂无数据'
})
</script>

<template>
  <div class="empty-state">
    <a-empty :description="description" :image="imageUrl || undefined">
      <slot />
    </a-empty>
  </div>
</template>

<style scoped>
.empty-state {
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: 200px;
  padding: 40px;
}
</style>
