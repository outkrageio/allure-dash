<script setup>
import { computed } from 'vue'
import { Doughnut } from 'vue-chartjs'
import { Chart as ChartJS, ArcElement, Tooltip, Legend } from 'chart.js'
import { formatDateTime, formatDuration, formatPercent, calculatePassRate } from '@/utils/formatters'
import { STATUS_COLORS } from '@/utils/constants'

ChartJS.register(ArcElement, Tooltip, Legend)

const props = defineProps({
  run: {
    type: Object,
    required: true,
  },
})

const passRate = computed(() => calculatePassRate(props.run.passed_count, props.run.total_count))

const chartData = computed(() => ({
  labels: ['Passed', 'Failed', 'Broken', 'Skipped', 'Unknown'],
  datasets: [
    {
      data: [
        props.run.passed_count,
        props.run.failed_count,
        props.run.broken_count,
        props.run.skipped_count,
        props.run.unknown_count,
      ],
      backgroundColor: [
        STATUS_COLORS.passed,
        STATUS_COLORS.failed,
        STATUS_COLORS.broken,
        STATUS_COLORS.skipped,
        STATUS_COLORS.unknown,
      ],
    },
  ],
}))

const chartOptions = {
  responsive: true,
  maintainAspectRatio: false,
  plugins: {
    legend: {
      position: 'right',
    },
  },
}
</script>

<template>
  <div class="bg-white rounded-lg border border-gray-200 p-6">
    <div class="flex items-center justify-between mb-4">
      <h1 class="text-xl font-bold text-gray-900">Test Run</h1>
      <span class="text-sm text-gray-500">{{ formatDateTime(run.created_at) }}</span>
    </div>
    <div class="grid gap-6 md:grid-cols-2">
      <div class="h-48">
        <Doughnut :data="chartData" :options="chartOptions" />
      </div>
      <div class="grid grid-cols-2 gap-4">
        <div>
          <p class="text-sm text-gray-500">Total Tests</p>
          <p class="text-2xl font-bold">{{ run.total_count }}</p>
        </div>
        <div>
          <p class="text-sm text-gray-500">Pass Rate</p>
          <p class="text-2xl font-bold" :class="passRate >= 0.9 ? 'text-green-600' : passRate >= 0.7 ? 'text-yellow-600' : 'text-red-600'">
            {{ formatPercent(passRate) }}
          </p>
        </div>
        <div>
          <p class="text-sm text-gray-500">Duration</p>
          <p class="text-lg font-medium">{{ formatDuration(run.duration_ms) }}</p>
        </div>
        <div>
          <p class="text-sm text-gray-500">Failed</p>
          <p class="text-lg font-medium text-red-600">{{ run.failed_count + run.broken_count }}</p>
        </div>
      </div>
    </div>
  </div>
</template>
