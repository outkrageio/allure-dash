<script setup>
import { formatDateTime } from '@/utils/formatters'

const props = defineProps({
  project: {
    type: Object,
    required: true,
  },
  runsCount: {
    type: Number,
    default: 0,
  },
})
</script>

<template>
  <div class="bg-white rounded-lg border border-gray-200 p-6">
    <div class="flex items-start justify-between gap-4">
      <div>
        <h1 class="text-2xl font-bold text-gray-900">{{ project.name }}</h1>
        <p v-if="project.description" class="text-gray-500 mt-1">
          {{ project.description }}
        </p>
      </div>
      <div class="text-sm text-gray-500">
        <p>Runs: <span class="text-gray-900 font-medium">{{ runsCount }}</span></p>
      </div>
    </div>

    <div class="mt-4 grid gap-4 sm:grid-cols-2">
      <div>
        <p class="text-sm text-gray-500">Created</p>
        <p class="text-sm font-medium text-gray-900">{{ formatDateTime(project.created_at) }}</p>
      </div>
      <div>
        <p class="text-sm text-gray-500">Last Updated</p>
        <p class="text-sm font-medium text-gray-900">{{ formatDateTime(project.updated_at) }}</p>
      </div>
    </div>
  </div>
</template>
