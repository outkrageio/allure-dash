<script setup>
import { computed, ref } from 'vue'
import { RouterLink } from 'vue-router'
import StatusBadge from '@/components/common/StatusBadge.vue'
import { formatDateTime, formatDuration, formatPercent, calculatePassRate } from '@/utils/formatters'

const props = defineProps({
  runs: {
    type: Array,
    required: true,
  },
  projectId: {
    type: Number,
    required: true,
  },
})

function getOverallStatus(run) {
  if (run.failed_count > 0) return 'failed'
  if (run.broken_count > 0) return 'broken'
  if (run.passed_count === run.total_count) return 'passed'
  if (run.skipped_count === run.total_count) return 'skipped'
  return 'unknown'
}

const statusFilter = ref('all')
const searchQuery = ref('')

const filteredRuns = computed(() => {
  let filtered = props.runs
  if (statusFilter.value !== 'all') {
    filtered = filtered.filter((run) => getOverallStatus(run) === statusFilter.value)
  }
  const search = searchQuery.value.trim().toLowerCase()
  if (search) {
    filtered = filtered.filter((run) => {
      const dateString = formatDateTime(run.created_at).toLowerCase()
      return `${run.id}`.includes(search) || dateString.includes(search)
    })
  }
  return filtered
})

const hasFilters = computed(() => statusFilter.value !== 'all' || searchQuery.value.trim() !== '')

function clearFilters() {
  statusFilter.value = 'all'
  searchQuery.value = ''
}
</script>

<template>
  <div class="bg-white rounded-lg border border-gray-200">
    <div class="px-6 py-4 border-b border-gray-200">
      <div class="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h2 class="text-lg font-semibold text-gray-900">Run History</h2>
          <p class="text-sm text-gray-500">
            {{ filteredRuns.length }} of {{ runs.length }} runs
          </p>
        </div>
        <div class="flex flex-col gap-2 sm:flex-row sm:items-center">
          <select
            v-model="statusFilter"
            class="border border-gray-200 rounded-md px-3 py-2 text-sm text-gray-700 bg-white"
          >
            <option value="all">All statuses</option>
            <option value="passed">Passed</option>
            <option value="failed">Failed</option>
            <option value="broken">Broken</option>
            <option value="skipped">Skipped</option>
            <option value="unknown">Unknown</option>
          </select>
          <input
            v-model="searchQuery"
            type="text"
            placeholder="Search by date or ID"
            class="border border-gray-200 rounded-md px-3 py-2 text-sm text-gray-700 bg-white w-full sm:w-56"
          />
          <button
            v-if="hasFilters"
            type="button"
            class="text-sm text-gray-500 hover:text-gray-700"
            @click="clearFilters"
          >
            Clear
          </button>
        </div>
      </div>
    </div>
    <div v-if="runs.length === 0" class="px-6 py-8 text-center text-gray-500">
      No test runs yet
    </div>
    <div v-else-if="filteredRuns.length === 0" class="px-6 py-8 text-center text-gray-500">
      No runs match the current filters
    </div>
    <div v-else class="overflow-x-auto">
      <table class="min-w-full divide-y divide-gray-200">
        <thead class="bg-gray-50">
          <tr>
            <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Date</th>
            <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Status</th>
            <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Tests</th>
            <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Pass Rate</th>
            <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Duration</th>
          </tr>
        </thead>
        <tbody class="bg-white divide-y divide-gray-200">
          <tr v-for="run in filteredRuns" :key="run.id" class="hover:bg-gray-50">
            <td class="px-6 py-4 whitespace-nowrap">
              <RouterLink
                :to="{ name: 'RunDetail', params: { projectId, runId: run.id } }"
                class="text-indigo-600 hover:text-indigo-900"
              >
                {{ formatDateTime(run.created_at) }}
              </RouterLink>
            </td>
            <td class="px-6 py-4 whitespace-nowrap">
              <StatusBadge :status="getOverallStatus(run)" />
            </td>
            <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
              <span class="text-allure-passed">{{ run.passed_count }}</span> /
              <span class="text-allure-failed">{{ run.failed_count }}</span> /
              <span class="text-gray-400">{{ run.total_count }}</span>
            </td>
            <td class="px-6 py-4 whitespace-nowrap text-sm">
              <span :class="calculatePassRate(run.passed_count, run.total_count) >= 0.9 ? 'text-green-600' : calculatePassRate(run.passed_count, run.total_count) >= 0.7 ? 'text-yellow-600' : 'text-red-600'">
                {{ formatPercent(calculatePassRate(run.passed_count, run.total_count)) }}
              </span>
            </td>
            <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
              {{ formatDuration(run.duration_ms) }}
            </td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>
