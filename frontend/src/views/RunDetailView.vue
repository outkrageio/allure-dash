<script setup>
import { ref, onMounted, computed } from 'vue'
import { useRoute } from 'vue-router'
import { useRunsStore } from '@/stores/runs'
import RunSummary from '@/components/run/RunSummary.vue'
import TestCaseList from '@/components/run/TestCaseList.vue'

const route = useRoute()
const runsStore = useRunsStore()
const loading = ref(true)

const projectId = computed(() => parseInt(route.params.projectId))
const runId = computed(() => parseInt(route.params.runId))

onMounted(async () => {
  try {
    await runsStore.fetchRun(projectId.value, runId.value)
  } finally {
    loading.value = false
  }
})
</script>

<template>
  <div>
    <div v-if="loading" class="flex justify-center py-12">
      <div class="animate-spin rounded-full h-8 w-8 border-b-2 border-indigo-600"></div>
    </div>

    <template v-else-if="runsStore.currentRun">
      <RunSummary :run="runsStore.currentRun" class="mb-8" />
      <TestCaseList
        :project-id="projectId"
        :run-id="runId"
        :test-cases="runsStore.testCases"
      />
    </template>

    <div v-else class="text-center py-12">
      <p class="text-gray-500">Test run not found</p>
    </div>
  </div>
</template>
