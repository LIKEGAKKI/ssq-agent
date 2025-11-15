<script setup lang="ts">
interface Props {
  text?: string
  size?: 'small' | 'medium' | 'large'
}

const props = withDefaults(defineProps<Props>(), {
  text: '加载中...',
  size: 'medium'
})

const sizeClass = computed(() => {
  const sizes = {
    small: 'w-6 h-6',
    medium: 'w-10 h-10',
    large: 'w-16 h-16'
  }
  return sizes[props.size]
})
</script>

<template>
  <div class="loading-container">
    <div :class="['spinner', sizeClass]">
      <div class="ball ball-1" />
      <div class="ball ball-2" />
      <div class="ball ball-3" />
    </div>
    <p v-if="text" class="loading-text">{{ text }}</p>
  </div>
</template>

<style scoped>
.loading-container {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 40px;
}

.spinner {
  position: relative;
  display: flex;
  align-items: center;
  justify-content: center;
}

.ball {
  position: absolute;
  width: 25%;
  height: 25%;
  border-radius: 50%;
  animation: rotate 1.2s ease-in-out infinite;
}

.ball-1 {
  background: #ff4d4f;
  animation-delay: 0s;
}

.ball-2 {
  background: #1890ff;
  animation-delay: 0.4s;
}

.ball-3 {
  background: #52c41a;
  animation-delay: 0.8s;
}

@keyframes rotate {
  0%, 100% {
    transform: translate(0, 0);
  }
  25% {
    transform: translate(100%, 0);
  }
  50% {
    transform: translate(100%, 100%);
  }
  75% {
    transform: translate(0, 100%);
  }
}

.loading-text {
  margin-top: 16px;
  color: #666;
  font-size: 14px;
}
</style>
