<script setup>
import { computed } from 'vue'
import { STATUS_LABELS } from '@/utils/constants'

const props = defineProps({
  status: {
    type: String,
    required: true,
    validator: (value) => ['passed', 'failed', 'broken', 'skipped', 'unknown'].includes(value),
  },
  size: {
    type: String,
    default: 'sm',
    validator: (value) => ['xs', 'sm', 'md'].includes(value),
  },
})

const label = computed(() => STATUS_LABELS[props.status] || props.status)

const classes = computed(() => {
  const sizeClasses = {
    xs: 'text-xs px-1.5 py-0.5',
    sm: 'text-xs px-2 py-1',
    md: 'text-sm px-2.5 py-1',
  }

  const colorClasses = {
    passed: 'bg-green-100 text-green-800',
    failed: 'bg-red-100 text-red-800',
    broken: 'bg-yellow-100 text-yellow-800',
    skipped: 'bg-gray-100 text-gray-800',
    unknown: 'bg-purple-100 text-purple-800',
  }

  return [
    'inline-flex items-center font-medium rounded-full',
    sizeClasses[props.size],
    colorClasses[props.status],
  ]
})
</script>

<template>
  <span :class="classes">{{ label }}</span>
</template>
