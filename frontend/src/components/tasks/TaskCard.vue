<script setup lang="ts">
import { CalendarClock, MessageSquareText } from 'lucide-vue-next'

import StatusBadge from '@/components/common/StatusBadge.vue'
import UserAvatar from '@/components/common/UserAvatar.vue'
import type { Task } from '@/types'
import { formatDate, isOverdue, priorityLabels } from '@/utils/format'

defineProps<{ task: Task }>()
defineEmits<{ select: [task: Task] }>()

function priorityTone(priority: Task['priority']) {
  return priority === 'URGENT' ? 'red' : priority === 'HIGH' ? 'amber' : priority === 'MEDIUM' ? 'blue' : 'gray'
}
</script>

<template>
  <article
    class="group cursor-grab rounded-2xl border border-gray-100 bg-white p-4 shadow-sm transition hover:-translate-y-0.5 hover:border-brand-200 hover:shadow-md active:cursor-grabbing"
    @click="$emit('select', task)"
  >
    <div class="flex items-start justify-between gap-3">
      <StatusBadge :label="priorityLabels[task.priority]" :tone="priorityTone(task.priority)" />
      <span v-if="task.comments_count" class="flex items-center gap-1 text-xs font-semibold text-gray-400"><MessageSquareText :size="14" />{{ task.comments_count }}</span>
    </div>
    <h4 class="mt-3 text-sm font-extrabold leading-5 text-gray-900 group-hover:text-brand-700">{{ task.title }}</h4>
    <p v-if="task.description" class="mt-2 line-clamp-2 text-xs leading-5 text-gray-500">{{ task.description }}</p>
    <footer class="mt-4 flex items-center justify-between gap-3 border-t border-gray-100 pt-3">
      <span
        class="flex items-center gap-1.5 text-xs font-semibold"
        :class="isOverdue(task.due_date, task.status) ? 'text-red-600' : 'text-gray-500'"
      >
        <CalendarClock :size="14" />{{ formatDate(task.due_date, { day: '2-digit', month: 'short' }) }}
      </span>
      <UserAvatar v-if="task.assigned_to" :name="task.assigned_to.name" :avatar-url="task.assigned_to.avatar_url" size="sm" />
      <span v-else class="grid h-8 w-8 place-items-center rounded-full border border-dashed border-gray-300 text-xs font-bold text-gray-400">?</span>
    </footer>
  </article>
</template>
