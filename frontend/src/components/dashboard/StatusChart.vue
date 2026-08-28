<script setup lang="ts">
import { ArcElement, Chart as ChartJS, Legend, Tooltip } from 'chart.js'
import { computed } from 'vue'
import { Doughnut } from 'vue-chartjs'

import type { TaskStatus } from '@/types'

ChartJS.register(ArcElement, Tooltip, Legend)

const props = defineProps<{ values: Record<TaskStatus, number> }>()

const data = computed(() => ({
  labels: ['À faire', 'En cours', 'Terminées'],
  datasets: [
    {
      data: [props.values.TODO, props.values.IN_PROGRESS, props.values.DONE],
      backgroundColor: ['#cbd5e1', '#6c5ce7', '#10b981'],
      borderWidth: 0,
      hoverOffset: 4,
    },
  ],
}))

const options = {
  responsive: true,
  maintainAspectRatio: false,
  cutout: '72%',
  plugins: {
    legend: {
      position: 'bottom' as const,
      labels: { usePointStyle: true, padding: 18, color: '#6b7280', font: { family: 'Inter', size: 12 } },
    },
  },
}
</script>

<template>
  <div class="h-72"><Doughnut :data="data" :options="options" /></div>
</template>
