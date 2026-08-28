<script setup lang="ts">
import { ChevronRight } from 'lucide-vue-next'

import ProgressBar from '@/components/common/ProgressBar.vue'
import type { ProjectProgress } from '@/types'
import { formatDate } from '@/utils/format'

defineProps<{ projects: ProjectProgress[] }>()
</script>

<template>
  <div class="divide-y divide-gray-100">
    <RouterLink
      v-for="project in projects"
      :key="project.id"
      :to="{ name: 'project-detail', params: { id: project.id } }"
      class="group grid gap-4 py-4 first:pt-0 last:pb-0 sm:grid-cols-[minmax(0,1fr)_minmax(180px,0.8fr)_auto] sm:items-center"
    >
      <div class="min-w-0">
        <div class="flex items-center gap-2">
          <span class="h-2.5 w-2.5 rounded-full" :style="{ backgroundColor: project.color }" />
          <p class="truncate text-sm font-bold text-gray-900 group-hover:text-brand-700">{{ project.name }}</p>
        </div>
        <p class="mt-1 text-xs text-gray-500">{{ project.manager }} · fin {{ formatDate(project.end_date) }}</p>
      </div>
      <ProgressBar :value="project.progress" :color="project.color" />
      <ChevronRight :size="18" class="hidden text-gray-300 transition group-hover:translate-x-1 group-hover:text-brand-600 sm:block" />
    </RouterLink>
  </div>
</template>
