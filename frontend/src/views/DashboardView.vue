<script setup>
import { ref, onMounted } from 'vue'
import { useProjectsStore } from '@/stores/projects'
import ProjectList from '@/components/dashboard/ProjectList.vue'
import OverviewStats from '@/components/dashboard/OverviewStats.vue'

const projectsStore = useProjectsStore()
const loading = ref(true)

onMounted(async () => {
  try {
    await projectsStore.fetchProjects()
  } finally {
    loading.value = false
  }
})
</script>

<template>
  <div>
    <h1 class="text-2xl font-bold text-gray-900 mb-6">Dashboard</h1>

    <div v-if="loading" class="flex justify-center py-12">
      <div class="animate-spin rounded-full h-8 w-8 border-b-2 border-indigo-600"></div>
    </div>

    <template v-else>
      <OverviewStats :projects="projectsStore.projects" class="mb-8" />
      <ProjectList :projects="projectsStore.projects" />
    </template>
  </div>
</template>
