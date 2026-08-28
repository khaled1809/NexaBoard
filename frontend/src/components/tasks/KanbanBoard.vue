<script setup lang="ts">
import { CheckCircle2, Circle, CircleDotDashed, Plus } from 'lucide-vue-next'
import { reactive, watch } from 'vue'
import draggable from 'vuedraggable'

import TaskCard from '@/components/tasks/TaskCard.vue'
import type { Task, TaskStatus } from '@/types'

const props = defineProps<{ tasks: Task[] }>()
const emit = defineEmits<{
  move: [task: Task, status: TaskStatus, position: number]
  select: [task: Task]
  create: [status: TaskStatus]
}>()

const columnDefinitions = [
  { status: 'TODO' as const, label: 'À faire', icon: Circle, dot: 'bg-gray-400' },
  { status: 'IN_PROGRESS' as const, label: 'En cours', icon: CircleDotDashed, dot: 'bg-brand-500' },
  { status: 'DONE' as const, label: 'Terminées', icon: CheckCircle2, dot: 'bg-emerald-500' },
]

const columns = reactive<Record<TaskStatus, Task[]>>({ TODO: [], IN_PROGRESS: [], DONE: [] })

function syncColumns() {
  for (const status of Object.keys(columns) as TaskStatus[]) {
    columns[status] = props.tasks
      .filter((task) => task.status === status)
      .sort((a, b) => a.position - b.position || a.id - b.id)
  }
}

watch(() => props.tasks, syncColumns, { immediate: true, deep: true })

interface DragChange {
  added?: { element: Task; newIndex: number }
  moved?: { element: Task; newIndex: number }
}

function handleChange(status: TaskStatus, event: DragChange) {
  const change = event.added ?? event.moved
  if (!change) return
  emit('move', change.element, status, change.newIndex)
}
</script>

<template>
  <div class="grid items-start gap-5 xl:grid-cols-3">
    <section v-for="column in columnDefinitions" :key="column.status" class="min-w-0 rounded-2xl bg-gray-100/70 p-3">
      <header class="mb-3 flex items-center justify-between px-1 py-1">
        <div class="flex items-center gap-2.5">
          <span class="h-2.5 w-2.5 rounded-full" :class="column.dot" />
          <h3 class="text-sm font-black text-gray-800">{{ column.label }}</h3>
          <span class="rounded-full bg-white px-2 py-0.5 text-xs font-bold text-gray-500 shadow-sm">{{ columns[column.status].length }}</span>
        </div>
        <button class="focus-ring rounded-lg p-1.5 text-gray-500 hover:bg-white hover:text-brand-700" :title="`Ajouter dans ${column.label}`" @click="emit('create', column.status)">
          <Plus :size="17" />
        </button>
      </header>

      <draggable
        v-model="columns[column.status]"
        item-key="id"
        group="nexaboard-kanban"
        class="min-h-32 space-y-3"
        ghost-class="opacity-40"
        drag-class="rotate-1"
        :animation="180"
        @change="handleChange(column.status, $event)"
      >
        <template #item="{ element }">
          <TaskCard :task="element" @select="emit('select', $event)" />
        </template>
      </draggable>

      <button class="mt-3 flex w-full items-center justify-center gap-2 rounded-xl border border-dashed border-gray-300 py-2.5 text-xs font-bold text-gray-500 transition hover:border-brand-300 hover:bg-white hover:text-brand-700" @click="emit('create', column.status)">
        <Plus :size="15" />Ajouter une tâche
      </button>
    </section>
  </div>
</template>
