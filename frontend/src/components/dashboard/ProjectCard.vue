<script setup>
import { computed } from 'vue'
import { RouterLink } from 'vue-router'
import StatusBadge from '@/components/common/StatusBadge.vue'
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

const overallStatus = computed(() => {
  if (!lastRun.value) return null
  if (lastRun.value.failed_count > 0) return 'failed'
  if (lastRun.value.broken_count > 0) return 'broken'
  if (lastRun.value.passed_count === lastRun.value.total_count) return 'passed'
  return 'unknown'
})
</script>

<template>
  <RouterLink
    :to="{ name: 'Project', params: { projectId: project.id } }"
    class="block bg-white rounded-lg border border-gray-200 p-4 hover:shadow-md transition-shadow"
  >
    <div class="flex items-start justify-between mb-3">
      <h3 class="font-semibold text-gray-900">{{ project.name }}</h3>
      <StatusBadge v-if="overallStatus" :status="overallStatus" />
    </div>
    <p v-if="project.description" class="text-sm text-gray-500 mb-3 line-clamp-2">
      {{ project.description }}
    </p>
    <div v-if="lastRun" class="text-sm">
      <div class="flex justify-between text-gray-600 mb-1">
        <span>Last run</span>
        <span>{{ formatRelativeTime(lastRun.created_at) }}</span>
      </div>
      <div class="flex justify-between text-gray-600">
        <span>Pass rate</span>
        <span :class="passRate >= 0.9 ? 'text-green-600' : passRate >= 0.7 ? 'text-yellow-600' : 'text-red-600'">
          {{ formatPercent(passRate) }}
        </span>
      </div>
      <div class="flex gap-2 mt-2 text-xs">
        <span class="text-allure-passed">{{ lastRun.passed_count }} passed</span>
        <span class="text-allure-failed">{{ lastRun.failed_count }} failed</span>
        <span v-if="lastRun.broken_count" class="text-allure-broken">{{ lastRun.broken_count }} broken</span>
      </div>
    </div>
    <div v-else class="text-sm text-gray-400">
      No test runs yet
    </div>
  </RouterLink>
</template>
