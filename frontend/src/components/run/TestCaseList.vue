<script setup>
import { ref, computed } from 'vue'
import StatusBadge from '@/components/common/StatusBadge.vue'
import TestCaseDetail from './TestCaseDetail.vue'
import { formatDuration } from '@/utils/formatters'
import { STATUS_ORDER } from '@/utils/constants'

const props = defineProps({
  testCases: {
    type: Array,
    required: true,
  },
  projectId: {
    type: Number,
    required: true,
  },
  runId: {
    type: Number,
    required: true,
  },
})

const searchQuery = ref('')
const statusFilter = ref('')
const expandedCase = ref(null)

const filteredCases = computed(() => {
  let cases = [...props.testCases]

  if (statusFilter.value) {
    cases = cases.filter((tc) => tc.status === statusFilter.value)
  }

  if (searchQuery.value) {
    const query = searchQuery.value.toLowerCase()
    cases = cases.filter(
      (tc) =>
        tc.name.toLowerCase().includes(query) ||
        tc.full_name?.toLowerCase().includes(query)
    )
  }

  // Sort by status (failed first) then by name
  cases.sort((a, b) => {
    const statusDiff = STATUS_ORDER.indexOf(a.status) - STATUS_ORDER.indexOf(b.status)
    if (statusDiff !== 0) return statusDiff
    return a.name.localeCompare(b.name)
  })

  return cases
})

const statusCounts = computed(() => {
  const counts = {}
  for (const tc of props.testCases) {
    counts[tc.status] = (counts[tc.status] || 0) + 1
  }
  return counts
})

function toggleExpand(caseId) {
  expandedCase.value = expandedCase.value === caseId ? null : caseId
}
</script>

<template>
  <div class="bg-white rounded-lg border border-gray-200">
    <div class="px-6 py-4 border-b border-gray-200">
      <div class="flex flex-col sm:flex-row sm:items-center gap-4">
        <h2 class="text-lg font-semibold text-gray-900">Test Cases</h2>
        <div class="flex-1 flex flex-col sm:flex-row gap-3">
          <input
            v-model="searchQuery"
            type="text"
            placeholder="Search tests..."
            class="flex-1 px-3 py-2 border border-gray-300 rounded-md text-sm focus:ring-indigo-500 focus:border-indigo-500"
          />
          <select
            v-model="statusFilter"
            class="px-3 py-2 border border-gray-300 rounded-md text-sm focus:ring-indigo-500 focus:border-indigo-500"
          >
            <option value="">All statuses</option>
            <option value="passed">Passed ({{ statusCounts.passed || 0 }})</option>
            <option value="failed">Failed ({{ statusCounts.failed || 0 }})</option>
            <option value="broken">Broken ({{ statusCounts.broken || 0 }})</option>
            <option value="skipped">Skipped ({{ statusCounts.skipped || 0 }})</option>
          </select>
        </div>
      </div>
    </div>

    <div v-if="filteredCases.length === 0" class="px-6 py-8 text-center text-gray-500">
      No test cases found
    </div>

    <div v-else class="divide-y divide-gray-200">
      <div v-for="tc in filteredCases" :key="tc.id">
        <div
          class="px-6 py-4 flex items-center gap-4 cursor-pointer hover:bg-gray-50"
          @click="toggleExpand(tc.id)"
        >
          <svg
            class="w-4 h-4 text-gray-400 transition-transform"
            :class="{ 'rotate-90': expandedCase === tc.id }"
            fill="none"
            stroke="currentColor"
            viewBox="0 0 24 24"
          >
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 5l7 7-7 7" />
          </svg>
          <StatusBadge :status="tc.status" size="xs" />
          <div class="flex-1 min-w-0">
            <p class="font-medium text-gray-900 truncate">{{ tc.name }}</p>
            <p v-if="tc.full_name" class="text-xs text-gray-500 truncate">{{ tc.full_name }}</p>
          </div>
          <span class="text-sm text-gray-500">{{ formatDuration(tc.duration_ms) }}</span>
        </div>
        <TestCaseDetail
          v-if="expandedCase === tc.id"
          :test-case="tc"
          :project-id="projectId"
          :run-id="runId"
        />
      </div>
    </div>
  </div>
</template>
