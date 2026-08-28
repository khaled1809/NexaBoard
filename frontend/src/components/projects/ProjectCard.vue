<script setup lang="ts">
import { CalendarDays, CheckCircle2, MoreHorizontal, Users } from 'lucide-vue-next'

import ProgressBar from '@/components/common/ProgressBar.vue'
import StatusBadge from '@/components/common/StatusBadge.vue'
import UserAvatar from '@/components/common/UserAvatar.vue'
import type { Project } from '@/types'
import { formatDate, projectStatusLabels } from '@/utils/format'

withDefaults(defineProps<{ project: Project; canEdit?: boolean }>(), { canEdit: false })

defineEmits<{ edit: [project: Project] }>()

function tone(status: Project['status']) {
  return status === 'COMPLETED' ? 'green' : status === 'ACTIVE' ? 'blue' : status === 'ON_HOLD' ? 'amber' : 'gray'
}
</script>

<template>
  <article class="group relative overflow-hidden rounded-2xl border border-gray-100 bg-white p-5 shadow-sm transition hover:-translate-y-0.5 hover:shadow-lg">
    <div class="absolute inset-x-0 top-0 h-1" :style="{ backgroundColor: project.color }" />
    <div class="flex items-start justify-between gap-4">
      <RouterLink :to="{ name: 'project-detail', params: { id: project.id } }" class="min-w-0 flex-1">
        <div class="flex items-center gap-2"><StatusBadge :label="projectStatusLabels[project.status]" :tone="tone(project.status)" /></div>
        <h3 class="mt-3 truncate text-lg font-black tracking-tight text-gray-950 group-hover:text-brand-700">{{ project.name }}</h3>
        <p class="mt-2 line-clamp-2 min-h-10 text-sm leading-5 text-gray-500">{{ project.description || 'Aucune description.' }}</p>
      </RouterLink>
      <div class="relative">
        <button v-if="canEdit" class="rounded-lg p-2 text-gray-400 hover:bg-gray-100" aria-label="Modifier le projet" @click="$emit('edit', project)"><MoreHorizontal :size="19" /></button>
      </div>
    </div>

    <div class="mt-5"><ProgressBar :value="project.progress" :color="project.color" /></div>

    <div class="mt-5 grid grid-cols-2 gap-3 rounded-xl bg-gray-50 p-3 text-xs text-gray-500">
      <span class="flex items-center gap-2"><CalendarDays :size="15" />{{ formatDate(project.end_date, { day: '2-digit', month: 'short' }) }}</span>
      <span class="flex items-center justify-end gap-2"><CheckCircle2 :size="15" />{{ project.task_counts.done }}/{{ project.task_counts.total }}</span>
    </div>

    <footer class="mt-5 flex items-center justify-between">
      <div class="flex -space-x-2">
        <UserAvatar v-for="member in project.members.slice(0, 4)" :key="member.id" :name="member.name" :avatar-url="member.avatar_url" size="sm" />
        <span v-if="project.member_count > 4" class="grid h-8 w-8 place-items-center rounded-full bg-gray-100 text-xs font-bold text-gray-600 ring-2 ring-white">+{{ project.member_count - 4 }}</span>
      </div>
      <span class="flex items-center gap-1.5 text-xs font-semibold text-gray-500"><Users :size="15" />{{ project.member_count }} membre{{ project.member_count > 1 ? 's' : '' }}</span>
    </footer>
  </article>
</template>
