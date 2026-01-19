<script setup>
import { ref } from 'vue'
import StatusBadge from '@/components/common/StatusBadge.vue'
import { formatDuration } from '@/utils/formatters'

defineProps({
  steps: {
    type: Array,
    required: true,
  },
  depth: {
    type: Number,
    default: 0,
  },
})

const expandedSteps = ref(new Set())

function toggleStep(stepId) {
  if (expandedSteps.value.has(stepId)) {
    expandedSteps.value.delete(stepId)
  } else {
    expandedSteps.value.add(stepId)
  }
}
</script>

<template>
  <div class="border border-gray-200 rounded-md overflow-hidden bg-white">
    <div v-for="(step, index) in steps" :key="step.id || index" class="border-b border-gray-200 last:border-b-0">
      <div
        class="flex items-center gap-2 px-3 py-2 hover:bg-gray-50"
        :class="{ 'cursor-pointer': step.steps?.length }"
        :style="{ paddingLeft: `${depth * 16 + 12}px` }"
        @click="step.steps?.length && toggleStep(step.id || index)"
      >
        <svg
          v-if="step.steps?.length"
          class="w-3 h-3 text-gray-400 transition-transform flex-shrink-0"
          :class="{ 'rotate-90': expandedSteps.has(step.id || index) }"
          fill="none"
          stroke="currentColor"
          viewBox="0 0 24 24"
        >
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 5l7 7-7 7" />
        </svg>
        <div v-else class="w-3"></div>
        <StatusBadge v-if="step.status" :status="step.status" size="xs" />
        <span class="flex-1 text-sm text-gray-700 truncate">{{ step.name }}</span>
        <span v-if="step.duration_ms" class="text-xs text-gray-400">{{ formatDuration(step.duration_ms) }}</span>
      </div>

      <!-- Error message -->
      <div v-if="step.status_message" class="px-3 py-2 bg-red-50 text-xs text-red-700" :style="{ paddingLeft: `${depth * 16 + 32}px` }">
        {{ step.status_message }}
      </div>

      <!-- Nested steps -->
      <div v-if="step.steps?.length && expandedSteps.has(step.id || index)">
        <StepViewer :steps="step.steps" :depth="depth + 1" />
      </div>
    </div>
  </div>
</template>
