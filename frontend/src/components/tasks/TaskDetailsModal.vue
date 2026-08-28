<script setup lang="ts">
import { CalendarClock, MessageSquareText, Pencil, Send, Trash2, UserRound } from 'lucide-vue-next'
import { ref, watch } from 'vue'

import BaseButton from '@/components/common/BaseButton.vue'
import BaseModal from '@/components/common/BaseModal.vue'
import StatusBadge from '@/components/common/StatusBadge.vue'
import UserAvatar from '@/components/common/UserAvatar.vue'
import type { Comment, Task } from '@/types'
import { formatDate, formatDateTime, priorityLabels, taskStatusLabels } from '@/utils/format'

const props = withDefaults(
  defineProps<{
    open: boolean
    task: Task | null
    comments: Comment[]
    loadingComments?: boolean
    canDelete?: boolean
  }>(),
  { loadingComments: false, canDelete: false },
)
const emit = defineEmits<{ close: []; edit: [task: Task]; remove: [task: Task]; addComment: [body: string] }>()
const comment = ref('')

watch(() => props.open, () => { comment.value = '' })

function submitComment() {
  const body = comment.value.trim()
  if (!body) return
  emit('addComment', body)
  comment.value = ''
}
</script>

<template>
  <BaseModal :open="open" :title="task?.title ?? 'Tâche'" size="lg" @close="emit('close')">
    <div v-if="task" class="grid gap-8 lg:grid-cols-[minmax(0,1fr)_300px]">
      <section>
        <div class="flex flex-wrap items-center gap-2">
          <StatusBadge :label="taskStatusLabels[task.status]" :tone="task.status === 'DONE' ? 'green' : task.status === 'IN_PROGRESS' ? 'blue' : 'gray'" />
          <StatusBadge :label="priorityLabels[task.priority]" :tone="task.priority === 'URGENT' ? 'red' : task.priority === 'HIGH' ? 'amber' : 'purple'" />
        </div>
        <p class="mt-5 whitespace-pre-wrap text-sm leading-7 text-gray-600">{{ task.description || 'Aucune description.' }}</p>

        <div class="mt-6 grid gap-3 rounded-2xl bg-gray-50 p-4 sm:grid-cols-2">
          <div class="flex items-center gap-3"><span class="rounded-xl bg-white p-2 text-gray-500"><UserRound :size="17" /></span><div><p class="text-xs text-gray-400">Assignée à</p><p class="text-sm font-bold text-gray-800">{{ task.assigned_to?.name || 'Personne' }}</p></div></div>
          <div class="flex items-center gap-3"><span class="rounded-xl bg-white p-2 text-gray-500"><CalendarClock :size="17" /></span><div><p class="text-xs text-gray-400">Date limite</p><p class="text-sm font-bold text-gray-800">{{ formatDate(task.due_date) }}</p></div></div>
        </div>

        <div class="mt-8 flex items-center justify-between">
          <h3 class="flex items-center gap-2 text-sm font-black text-gray-900"><MessageSquareText :size="18" />Commentaires <span class="text-gray-400">{{ comments.length }}</span></h3>
        </div>
        <div class="mt-4 space-y-4">
          <p v-if="loadingComments" class="text-sm text-gray-500">Chargement des commentaires…</p>
          <article v-for="item in comments" :key="item.id" class="flex gap-3">
            <UserAvatar :name="item.author.name" :avatar-url="item.author.avatar_url" size="sm" />
            <div class="min-w-0 flex-1 rounded-2xl bg-gray-50 px-4 py-3">
              <div class="flex items-center justify-between gap-3"><p class="text-sm font-bold text-gray-800">{{ item.author.name }}</p><time class="text-[11px] text-gray-400">{{ formatDateTime(item.created_at) }}</time></div>
              <p class="mt-1 whitespace-pre-wrap text-sm leading-6 text-gray-600">{{ item.body }}</p>
            </div>
          </article>
          <p v-if="!loadingComments && !comments.length" class="rounded-xl border border-dashed border-gray-200 p-4 text-center text-sm text-gray-500">Aucun commentaire pour le moment.</p>
        </div>

        <form class="mt-5 flex gap-2" @submit.prevent="submitComment">
          <input v-model="comment" class="focus-ring min-w-0 flex-1 rounded-xl border border-gray-200 px-3.5 py-2.5 text-sm" placeholder="Ajouter un commentaire…" />
          <BaseButton type="submit" size="sm" :disabled="!comment.trim()"><Send :size="16" />Envoyer</BaseButton>
        </form>
      </section>

      <aside class="space-y-4 border-t border-gray-100 pt-6 lg:border-l lg:border-t-0 lg:pl-6 lg:pt-0">
        <div class="rounded-2xl border border-gray-100 p-4">
          <p class="text-xs font-bold uppercase tracking-wider text-gray-400">Projet</p>
          <p class="mt-2 text-sm font-bold text-gray-800">{{ task.project_name }}</p>
        </div>
        <div class="rounded-2xl border border-gray-100 p-4">
          <p class="text-xs font-bold uppercase tracking-wider text-gray-400">Créée par</p>
          <div class="mt-3 flex items-center gap-3"><UserAvatar :name="task.created_by.name" :avatar-url="task.created_by.avatar_url" size="sm" /><div><p class="text-sm font-bold text-gray-800">{{ task.created_by.name }}</p><p class="text-xs text-gray-500">{{ formatDateTime(task.created_at) }}</p></div></div>
        </div>
        <BaseButton variant="secondary" class="w-full" @click="emit('edit', task)"><Pencil :size="16" />Modifier</BaseButton>
        <BaseButton v-if="canDelete" variant="ghost" class="w-full text-red-600 hover:bg-red-50 hover:text-red-700" @click="emit('remove', task)"><Trash2 :size="16" />Supprimer</BaseButton>
      </aside>
    </div>
  </BaseModal>
</template>
