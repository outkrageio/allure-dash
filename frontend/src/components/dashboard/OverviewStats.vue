<script setup>
import { computed } from 'vue'

const props = defineProps({
  projects: {
    type: Array,
    required: true,
  },
})

const stats = computed(() => {
  const projectsWithRuns = props.projects.filter((p) => p.last_run)
  const totalPassed = projectsWithRuns.reduce((sum, p) => sum + (p.last_run?.passed_count || 0), 0)
  const totalFailed = projectsWithRuns.reduce((sum, p) => sum + (p.last_run?.failed_count || 0), 0)
  const totalBroken = projectsWithRuns.reduce((sum, p) => sum + (p.last_run?.broken_count || 0), 0)
  const totalTests = projectsWithRuns.reduce((sum, p) => sum + (p.last_run?.total_count || 0), 0)

  return {
    totalProjects: props.projects.length,
    projectsWithRuns: projectsWithRuns.length,
    totalTests,
    totalPassed,
    totalFailed,
    totalBroken,
    passRate: totalTests > 0 ? (totalPassed / totalTests * 100).toFixed(1) : 0,
  }
})
</script>

<template>
  <div class="grid gap-4 md:grid-cols-4">
    <div class="bg-white rounded-lg border border-gray-200 p-4">
      <p class="text-sm text-gray-500">Total Projects</p>
      <p class="text-2xl font-bold text-gray-900">{{ stats.totalProjects }}</p>
    </div>
    <div class="bg-white rounded-lg border border-gray-200 p-4">
      <p class="text-sm text-gray-500">Total Tests</p>
      <p class="text-2xl font-bold text-gray-900">{{ stats.totalTests }}</p>
    </div>
    <div class="bg-white rounded-lg border border-gray-200 p-4">
      <p class="text-sm text-gray-500">Overall Pass Rate</p>
      <p class="text-2xl font-bold" :class="stats.passRate >= 90 ? 'text-green-600' : stats.passRate >= 70 ? 'text-yellow-600' : 'text-red-600'">
        {{ stats.passRate }}%
      </p>
    </div>
    <div class="bg-white rounded-lg border border-gray-200 p-4">
      <p class="text-sm text-gray-500">Failed / Broken</p>
      <p class="text-2xl font-bold text-red-600">{{ stats.totalFailed + stats.totalBroken }}</p>
    </div>
  </div>
</template>
