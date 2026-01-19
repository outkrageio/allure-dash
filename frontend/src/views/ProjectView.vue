<script setup>
import { ref, onMounted, computed } from 'vue'
import { useRoute } from 'vue-router'
import { useProjectsStore } from '@/stores/projects'
import { useRunsStore } from '@/stores/runs'
import ProjectOverviewCard from '@/components/project/ProjectOverviewCard.vue'
import LatestRunSummary from '@/components/project/LatestRunSummary.vue'
import TrendChart from '@/components/project/TrendChart.vue'
import RunHistoryTable from '@/components/project/RunHistoryTable.vue'

const route = useRoute()
const projectsStore = useProjectsStore()
const runsStore = useRunsStore()
const loading = ref(true)

const projectId = computed(() => parseInt(route.params.projectId))

onMounted(async () => {
  try {
    await Promise.all([
      projectsStore.fetchProject(projectId.value),
      runsStore.fetchRuns(projectId.value),
    ])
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

    <template v-else-if="projectsStore.currentProject">
      <div class="grid gap-6 lg:grid-cols-3 mb-6">
        <ProjectOverviewCard
          :project="projectsStore.currentProject"
          :runs-count="runsStore.runs.length"
          class="lg:col-span-2"
        />
        <LatestRunSummary :project="projectsStore.currentProject" />
      </div>
      <TrendChart :project-id="projectId" class="mb-8" />
      <RunHistoryTable :runs="runsStore.runs" :project-id="projectId" />
    </template>

    <div v-else class="text-center py-12">
      <p class="text-gray-500">Project not found</p>
    </div>
  </div>
</template>
