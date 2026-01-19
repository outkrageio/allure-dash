<script setup>
import { ref, onMounted } from 'vue'
import StatusBadge from '@/components/common/StatusBadge.vue'
import StepViewer from './StepViewer.vue'
import { runsApi } from '@/services/runsApi'
import { formatDuration, formatDateTime } from '@/utils/formatters'

const props = defineProps({
  testCase: {
    type: Object,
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

const details = ref(null)
const loading = ref(true)

onMounted(async () => {
  try {
    const response = await runsApi.getTestCase(props.projectId, props.runId, props.testCase.id)
    details.value = response.data
  } catch (err) {
    console.error('Failed to load test case details:', err)
  } finally {
    loading.value = false
  }
})
</script>

<template>
  <div class="px-6 py-4 bg-gray-50 border-t border-gray-200">
    <div v-if="loading" class="flex justify-center py-4">
      <div class="animate-spin rounded-full h-6 w-6 border-b-2 border-indigo-600"></div>
    </div>

    <template v-else-if="details">
      <!-- Error Message -->
      <div v-if="details.status_message" class="mb-4 p-3 bg-red-50 border border-red-200 rounded-md">
        <p class="text-sm font-medium text-red-800">{{ details.status_message }}</p>
        <pre v-if="details.status_trace" class="mt-2 text-xs text-red-700 overflow-x-auto whitespace-pre-wrap">{{ details.status_trace }}</pre>
      </div>

      <!-- Description -->
      <div v-if="details.description" class="mb-4">
        <h4 class="text-sm font-medium text-gray-700 mb-1">Description</h4>
        <p class="text-sm text-gray-600">{{ details.description }}</p>
      </div>

      <!-- Timing -->
      <div class="mb-4 grid grid-cols-3 gap-4 text-sm">
        <div>
          <span class="text-gray-500">Started:</span>
          <span class="ml-1">{{ formatDateTime(details.start_time) }}</span>
        </div>
        <div>
          <span class="text-gray-500">Ended:</span>
          <span class="ml-1">{{ formatDateTime(details.stop_time) }}</span>
        </div>
        <div>
          <span class="text-gray-500">Duration:</span>
          <span class="ml-1">{{ formatDuration(details.duration_ms) }}</span>
        </div>
      </div>

      <!-- Labels -->
      <div v-if="details.labels?.length" class="mb-4">
        <h4 class="text-sm font-medium text-gray-700 mb-2">Labels</h4>
        <div class="flex flex-wrap gap-2">
          <span
            v-for="label in details.labels"
            :key="`${label.name}-${label.value}`"
            class="inline-flex items-center px-2 py-1 rounded-full text-xs bg-gray-100 text-gray-700"
          >
            <span class="font-medium">{{ label.name }}:</span>
            <span class="ml-1">{{ label.value }}</span>
          </span>
        </div>
      </div>

      <!-- Parameters -->
      <div v-if="details.parameters?.length" class="mb-4">
        <h4 class="text-sm font-medium text-gray-700 mb-2">Parameters</h4>
        <div class="bg-white rounded border border-gray-200 overflow-hidden">
          <table class="min-w-full text-sm">
            <tbody class="divide-y divide-gray-200">
              <tr v-for="param in details.parameters" :key="param.name">
                <td class="px-3 py-2 font-medium text-gray-900">{{ param.name }}</td>
                <td class="px-3 py-2 text-gray-600">{{ param.value }}</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>

      <!-- Steps -->
      <div v-if="details.steps?.length" class="mb-4">
        <h4 class="text-sm font-medium text-gray-700 mb-2">Steps</h4>
        <StepViewer :steps="details.steps" />
      </div>

      <!-- Attachments -->
      <div v-if="details.attachments?.length">
        <h4 class="text-sm font-medium text-gray-700 mb-2">Attachments</h4>
        <div class="flex flex-wrap gap-2">
          <a
            v-for="att in details.attachments"
            :key="att.id"
            :href="`/api/v1/attachments/${att.id}`"
            target="_blank"
            class="inline-flex items-center px-3 py-2 border border-gray-200 rounded-md text-sm text-gray-700 hover:bg-gray-100"
          >
            <svg class="w-4 h-4 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15.172 7l-6.586 6.586a2 2 0 102.828 2.828l6.414-6.586a4 4 0 00-5.656-5.656l-6.415 6.585a6 6 0 108.486 8.486L20.5 13" />
            </svg>
            {{ att.name || att.source }}
          </a>
        </div>
      </div>
    </template>
  </div>
</template>
