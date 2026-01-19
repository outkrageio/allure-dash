<script setup>
import { computed } from 'vue'
import { RouterLink } from 'vue-router'
import {
  calculatePassRate,
  formatDuration,
  formatPercent,
  formatRelativeTime,
} from '@/utils/formatters'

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
        <h2 class="text-lg font-semibold text-gray-900">Latest Run</h2>
        <p v-if="lastRun" class="text-sm text-gray-500 mt-1">
          {{ formatRelativeTime(lastRun.created_at) }}
        </p>
      </div>
      <RouterLink
        v-if="lastRun"
        :to="{ name: 'RunDetail', params: { projectId: project.id, runId: lastRun.id } }"
        class="text-sm text-indigo-600 hover:text-indigo-900"
      >
        View run
      </RouterLink>
    </div>

    <div v-if="lastRun" class="mt-4 space-y-3">
      <div class="flex items-center justify-between text-sm">
        <span class="text-gray-500">Pass Rate</span>
        <span
          class="font-medium"
          :class="passRate >= 0.9 ? 'text-green-600' : passRate >= 0.7 ? 'text-yellow-600' : 'text-red-600'"
        >
          {{ formatPercent(passRate) }}
        </span>
      </div>
      <div class="flex items-center justify-between text-sm">
        <span class="text-gray-500">Total Tests</span>
        <span class="font-medium text-gray-900">{{ lastRun.total_count }}</span>
      </div>
      <div class="flex items-center justify-between text-sm">
        <span class="text-gray-500">Duration</span>
        <span class="font-medium text-gray-900">{{ formatDuration(lastRun.duration_ms) }}</span>
      </div>
      <div class="flex flex-wrap gap-3 text-sm pt-2 border-t border-gray-100">
        <span class="text-allure-passed">{{ lastRun.passed_count }} passed</span>
        <span class="text-allure-failed">{{ lastRun.failed_count }} failed</span>
        <span class="text-allure-broken">{{ lastRun.broken_count }} broken</span>
        <span class="text-allure-skipped">{{ lastRun.skipped_count }} skipped</span>
      </div>
    </div>

    <div v-else class="mt-6 text-sm text-gray-500">
      No runs yet. Upload results to see the latest run summary.
    </div>
  </div>
</template>
