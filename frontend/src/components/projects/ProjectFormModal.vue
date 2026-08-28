<script setup lang="ts">
import { computed, reactive, watch } from 'vue'

import BaseButton from '@/components/common/BaseButton.vue'
import BaseModal from '@/components/common/BaseModal.vue'
import type { Project, ProjectPayload, User } from '@/types'

const props = defineProps<{
  open: boolean
  project?: Project | null
  users: User[]
  loading?: boolean
}>()

const emit = defineEmits<{ close: []; submit: [payload: ProjectPayload]; remove: [project: Project] }>()

const initial = (): ProjectPayload => ({
  name: '',
  description: '',
  status: 'PLANNING',
  color: '#6c5ce7',
  start_date: new Date().toISOString().slice(0, 10),
  end_date: '',
  member_ids: [],
})

const form = reactive<ProjectPayload>(initial())
const title = computed(() => (props.project ? 'Modifier le projet' : 'Créer un projet'))

watch(
  () => [props.open, props.project] as const,
  () => {
    Object.assign(form, initial())
    if (props.project) {
      Object.assign(form, {
        name: props.project.name,
        description: props.project.description,
        status: props.project.status,
        color: props.project.color,
        start_date: props.project.start_date,
        end_date: props.project.end_date,
        manager_id: props.project.manager.id,
        member_ids: props.project.members.map((member) => member.id),
      })
    }
  },
  { immediate: true },
)

function toggleMember(id: number) {
  const selected = new Set(form.member_ids ?? [])
  if (selected.has(id)) selected.delete(id)
  else selected.add(id)
  form.member_ids = [...selected]
}

function submit() {
  emit('submit', { ...form, member_ids: [...(form.member_ids ?? [])] })
}
</script>

<template>
  <BaseModal :open="open" :title="title" description="Définissez le calendrier, l'équipe et les objectifs du projet." size="lg" @close="emit('close')">
    <form class="space-y-5" @submit.prevent="submit">
      <div class="grid gap-4 sm:grid-cols-[1fr_90px]">
        <label class="space-y-2 text-sm font-semibold text-gray-700">
          Nom du projet
          <input v-model.trim="form.name" required maxlength="180" class="focus-ring w-full rounded-xl border border-gray-200 px-3.5 py-3 font-normal" placeholder="Ex. Site e-commerce" />
        </label>
        <label class="space-y-2 text-sm font-semibold text-gray-700">
          Couleur
          <input v-model="form.color" type="color" class="focus-ring h-12 w-full rounded-xl border border-gray-200 bg-white p-1.5" />
        </label>
      </div>

      <label class="space-y-2 text-sm font-semibold text-gray-700">
        Description
        <textarea v-model.trim="form.description" rows="3" class="focus-ring w-full resize-none rounded-xl border border-gray-200 px-3.5 py-3 font-normal" placeholder="Objectifs, livrables et contexte…" />
      </label>

      <div class="grid gap-4 sm:grid-cols-3">
        <label class="space-y-2 text-sm font-semibold text-gray-700">
          Statut
          <select v-model="form.status" class="focus-ring w-full rounded-xl border border-gray-200 bg-white px-3.5 py-3 font-normal">
            <option value="PLANNING">Planification</option><option value="ACTIVE">Actif</option><option value="ON_HOLD">En pause</option><option value="COMPLETED">Terminé</option>
          </select>
        </label>
        <label class="space-y-2 text-sm font-semibold text-gray-700">
          Date de début
          <input v-model="form.start_date" type="date" required class="focus-ring w-full rounded-xl border border-gray-200 px-3.5 py-3 font-normal" />
        </label>
        <label class="space-y-2 text-sm font-semibold text-gray-700">
          Date de fin
          <input v-model="form.end_date" type="date" required class="focus-ring w-full rounded-xl border border-gray-200 px-3.5 py-3 font-normal" />
        </label>
      </div>

      <label v-if="project" class="space-y-2 text-sm font-semibold text-gray-700">
        Manager
        <select v-model.number="form.manager_id" class="focus-ring w-full rounded-xl border border-gray-200 bg-white px-3.5 py-3 font-normal">
          <option v-for="user in users" :key="user.id" :value="user.id">{{ user.name }} — {{ user.email }}</option>
        </select>
      </label>

      <fieldset>
        <legend class="text-sm font-semibold text-gray-700">Membres</legend>
        <div class="mt-3 grid max-h-52 gap-2 overflow-y-auto rounded-xl border border-gray-200 p-3 scrollbar-thin sm:grid-cols-2">
          <label v-for="user in users" :key="user.id" class="flex cursor-pointer items-center gap-3 rounded-xl p-2.5 hover:bg-gray-50">
            <input type="checkbox" :checked="form.member_ids?.includes(user.id)" class="h-4 w-4 accent-brand-600" @change="toggleMember(user.id)" />
            <span class="min-w-0"><span class="block truncate text-sm font-bold text-gray-800">{{ user.name }}</span><span class="block truncate text-xs text-gray-500">{{ user.job_title || user.email }}</span></span>
          </label>
        </div>
      </fieldset>

      <div class="flex flex-wrap justify-end gap-3 border-t border-gray-100 pt-5">
        <BaseButton v-if="project" variant="danger" class="mr-auto" @click="emit('remove', project)">Supprimer</BaseButton>
        <BaseButton variant="secondary" @click="emit('close')">Annuler</BaseButton>
        <BaseButton type="submit" :loading="loading">{{ project ? 'Enregistrer' : 'Créer le projet' }}</BaseButton>
      </div>
    </form>
  </BaseModal>
</template>
