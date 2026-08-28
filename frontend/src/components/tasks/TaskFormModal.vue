<script setup lang="ts">
import { computed, reactive, watch } from 'vue'

import BaseButton from '@/components/common/BaseButton.vue'
import BaseModal from '@/components/common/BaseModal.vue'
import type { Task, TaskPayload, TaskStatus, User } from '@/types'

const props = withDefaults(
  defineProps<{
    open: boolean
    projectId: number
    members: User[]
    task?: Task | null
    initialStatus?: TaskStatus
    loading?: boolean
  }>(),
  { task: null, initialStatus: 'TODO', loading: false },
)
const emit = defineEmits<{ close: []; submit: [payload: TaskPayload] }>()

const blank = (): TaskPayload => ({
  project: props.projectId,
  title: '',
  description: '',
  status: props.initialStatus,
  priority: 'MEDIUM',
  due_date: null,
  assigned_to_id: null,
})
const form = reactive<TaskPayload>(blank())
const title = computed(() => (props.task ? 'Modifier la tâche' : 'Nouvelle tâche'))

watch(
  () => [props.open, props.task, props.initialStatus, props.projectId] as const,
  () => {
    Object.assign(form, blank())
    if (props.task) {
      Object.assign(form, {
        project: props.task.project,
        title: props.task.title,
        description: props.task.description,
        status: props.task.status,
        priority: props.task.priority,
        due_date: props.task.due_date,
        assigned_to_id: props.task.assigned_to?.id ?? null,
      })
    }
  },
  { immediate: true },
)
</script>

<template>
  <BaseModal :open="open" :title="title" description="Ajoutez les informations nécessaires pour que la tâche soit immédiatement actionnable." @close="emit('close')">
    <form class="space-y-5" @submit.prevent="emit('submit', { ...form })">
      <label class="space-y-2 text-sm font-semibold text-gray-700">
        Titre
        <input v-model.trim="form.title" required maxlength="220" class="focus-ring w-full rounded-xl border border-gray-200 px-3.5 py-3 font-normal" placeholder="Ex. Développer l'API" />
      </label>
      <label class="space-y-2 text-sm font-semibold text-gray-700">
        Description
        <textarea v-model.trim="form.description" rows="4" class="focus-ring w-full resize-none rounded-xl border border-gray-200 px-3.5 py-3 font-normal" placeholder="Critères d'acceptation, contexte, dépendances…" />
      </label>
      <div class="grid gap-4 sm:grid-cols-2">
        <label class="space-y-2 text-sm font-semibold text-gray-700">
          Statut
          <select v-model="form.status" class="focus-ring w-full rounded-xl border border-gray-200 bg-white px-3.5 py-3 font-normal">
            <option value="TODO">À faire</option><option value="IN_PROGRESS">En cours</option><option value="DONE">Terminée</option>
          </select>
        </label>
        <label class="space-y-2 text-sm font-semibold text-gray-700">
          Priorité
          <select v-model="form.priority" class="focus-ring w-full rounded-xl border border-gray-200 bg-white px-3.5 py-3 font-normal">
            <option value="LOW">Basse</option><option value="MEDIUM">Moyenne</option><option value="HIGH">Haute</option><option value="URGENT">Urgente</option>
          </select>
        </label>
        <label class="space-y-2 text-sm font-semibold text-gray-700">
          Assignée à
          <select v-model.number="form.assigned_to_id" class="focus-ring w-full rounded-xl border border-gray-200 bg-white px-3.5 py-3 font-normal">
            <option :value="null">Non assignée</option>
            <option v-for="member in members" :key="member.id" :value="member.id">{{ member.name }} — {{ member.job_title || member.email }}</option>
          </select>
        </label>
        <label class="space-y-2 text-sm font-semibold text-gray-700">
          Date limite
          <input v-model="form.due_date" type="date" class="focus-ring w-full rounded-xl border border-gray-200 px-3.5 py-3 font-normal" />
        </label>
      </div>
      <div class="flex justify-end gap-3 border-t border-gray-100 pt-5">
        <BaseButton variant="secondary" @click="emit('close')">Annuler</BaseButton>
        <BaseButton type="submit" :loading="loading">{{ task ? 'Enregistrer' : 'Créer la tâche' }}</BaseButton>
      </div>
    </form>
  </BaseModal>
</template>
