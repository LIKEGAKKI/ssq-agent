<script setup lang="ts">
import type { BallDisplayProps } from '@/types'

interface Props extends BallDisplayProps {}

const props = withDefaults(defineProps<Props>(), {
  size: 'medium',
  animated: false
})

const sizeClass = computed(() => {
  const sizes = {
    small: 'w-8 h-8 text-sm',
    medium: 'w-12 h-12 text-base',
    large: 'w-16 h-16 text-lg'
  }
  return sizes[props.size]
})

const colorClass = computed(() => {
  return props.type === 'red' ? 'ball-red' : 'ball-blue'
})

const formattedNumber = computed(() => {
  return String(props.number).padStart(2, '0')
})
</script>

<template>
  <div
    :class="[
      'ball',
      sizeClass,
      colorClass,
      { 'ball-animated': animated }
    ]"
  >
    {{ formattedNumber }}
  </div>
</template>

<style scoped>
.ball {
  border-radius: 9999px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: 700;
  color: white;
  box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.1), 0 4px 6px -2px rgba(0, 0, 0, 0.05);
  transition: all 0.3s ease;
}

.ball-red {
  background: linear-gradient(135deg, #f43f5e 0%, #dc2626 100%);
  box-shadow: 0 4px 6px rgba(239, 68, 68, 0.3);
}

.ball-blue {
  background: linear-gradient(135deg, #60a5fa 0%, #2563eb 100%);
  box-shadow: 0 4px 6px rgba(59, 130, 246, 0.3);
}

.ball:hover {
  transform: translateY(-2px);
  box-shadow: 0 6px 12px rgba(0, 0, 0, 0.2);
}

.ball-animated {
  animation: bounce 0.6s ease;
}

@keyframes bounce {
  0%, 100% {
    transform: translateY(0);
  }
  50% {
    transform: translateY(-10px);
  }
}
</style>
