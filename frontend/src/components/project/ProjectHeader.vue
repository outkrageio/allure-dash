<script setup>
import { computed } from 'vue'
import { formatRelativeTime, formatPercent, calculatePassRate } from '@/utils/formatters'

const props = defineProps({
  project: {
    type: Object,
    required: true,
  },
})

const lastRun = computed(() => props.project.last_run)

const passRate = computed(() => {
  if (!lastRun.value) return null
  return calculatePassRate(lastRun.value.passed_count, lastRun.value.total_count)
})
</script>

<template>
  <div class="bg-white rounded-lg border border-gray-200 p-6">
    <div class="flex items-start justify-between">
      <div>
        <h1 class="text-2xl font-bold text-gray-900">{{ project.name }}</h1>
        <p v-if="project.description" class="text-gray-500 mt-1">{{ project.description }}</p>
      </div>
    </div>
    <div v-if="lastRun" class="mt-4 grid gap-4 md:grid-cols-4">
      <div>
        <p class="text-sm text-gray-500">Last Run</p>
        <p class="font-medium">{{ formatRelativeTime(lastRun.created_at) }}</p>
      </div>
      <div>
        <p class="text-sm text-gray-500">Total Tests</p>
        <p class="font-medium">{{ lastRun.total_count }}</p>
      </div>
      <div>
        <p class="text-sm text-gray-500">Pass Rate</p>
        <p class="font-medium" :class="passRate >= 0.9 ? 'text-green-600' : passRate >= 0.7 ? 'text-yellow-600' : 'text-red-600'">
          {{ formatPercent(passRate) }}
        </p>
      </div>
      <div>
        <p class="text-sm text-gray-500">Status</p>
        <div class="flex gap-2 text-sm">
          <span class="text-allure-passed">{{ lastRun.passed_count }} passed</span>
          <span class="text-allure-failed">{{ lastRun.failed_count }} failed</span>
        </div>
      </div>
    </div>
  </div>
</template>
