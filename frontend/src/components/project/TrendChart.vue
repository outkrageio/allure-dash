<script setup>
import { ref, onMounted } from 'vue'
import { Line } from 'vue-chartjs'
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend,
  Filler,
} from 'chart.js'
import { projectsApi } from '@/services/projectsApi'
import { STATUS_COLORS } from '@/utils/constants'

ChartJS.register(CategoryScale, LinearScale, PointElement, LineElement, Title, Tooltip, Legend, Filler)

const props = defineProps({
  projectId: {
    type: Number,
    required: true,
  },
})

const loading = ref(true)
const chartData = ref(null)

const chartOptions = {
  responsive: true,
  maintainAspectRatio: false,
  plugins: {
    legend: {
      position: 'bottom',
    },
  },
  scales: {
    y: {
      beginAtZero: true,
      max: 100,
      title: {
        display: true,
        text: 'Pass Rate (%)',
      },
    },
  },
}

onMounted(async () => {
  try {
    const response = await projectsApi.getTrends(props.projectId, { days: 30 })
    const trends = response.data

    chartData.value = {
      labels: trends.map((t) => new Date(t.date).toLocaleDateString()),
      datasets: [
        {
          label: 'Pass Rate',
          data: trends.map((t) => (t.pass_rate * 100).toFixed(1)),
          borderColor: STATUS_COLORS.passed,
          backgroundColor: `${STATUS_COLORS.passed}20`,
          fill: true,
          tension: 0.3,
        },
      ],
    }
  } catch (err) {
    console.error('Failed to load trends:', err)
  } finally {
    loading.value = false
  }
})
</script>

<template>
  <div class="bg-white rounded-lg border border-gray-200 p-6">
    <h2 class="text-lg font-semibold text-gray-900 mb-4">Pass Rate Trend</h2>
    <div v-if="loading" class="h-64 flex items-center justify-center">
      <div class="animate-spin rounded-full h-8 w-8 border-b-2 border-indigo-600"></div>
    </div>
    <div v-else-if="chartData" class="h-64">
      <Line :data="chartData" :options="chartOptions" />
    </div>
    <div v-else class="h-64 flex items-center justify-center text-gray-500">
      No trend data available
    </div>
  </div>
</template>
