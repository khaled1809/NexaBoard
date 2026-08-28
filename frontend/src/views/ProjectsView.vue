<script setup lang="ts">
import { Plus, Search, SlidersHorizontal } from 'lucide-vue-next'
import { computed, onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'

import { usersApi } from '@/api'
import { getApiErrorMessage } from '@/api/client'
import BaseButton from '@/components/common/BaseButton.vue'
import EmptyState from '@/components/common/EmptyState.vue'
import ProjectCard from '@/components/projects/ProjectCard.vue'
import ProjectFormModal from '@/components/projects/ProjectFormModal.vue'
import { useAuthStore } from '@/stores/auth'
import { useProjectsStore } from '@/stores/projects'
import { useUiStore } from '@/stores/ui'
import type { Project, ProjectPayload, ProjectStatus, User } from '@/types'

const route = useRoute()
const router = useRouter()
const auth = useAuthStore()
const projects = useProjectsStore()
const ui = useUiStore()
const users = ref<User[]>([])
const search = ref('')
const statusFilter = ref<ProjectStatus | 'ALL'>('ALL')
const formOpen = ref(false)
const editing = ref<Project | null>(null)
const submitting = ref(false)

const filteredProjects = computed(() => {
  const query = search.value.toLowerCase().trim()
  return projects.items.filter((project) => {
    const matchesSearch = !query || `${project.name} ${project.description} ${project.manager.name}`.toLowerCase().includes(query)
    const matchesStatus = statusFilter.value === 'ALL' || project.status === statusFilter.value
    return matchesSearch && matchesStatus
  })
})

function openCreate() {
  editing.value = null
  formOpen.value = true
}

function openEdit(project: Project) {
  editing.value = project
  formOpen.value = true
}

async function save(payload: ProjectPayload) {
  submitting.value = true
  try {
    if (editing.value) {
      await projects.update(editing.value.id, payload)
      ui.notify('Projet mis à jour')
    } else {
      const project = await projects.create(payload)
      ui.notify('Projet créé', 'success', `${project.name} est prêt à accueillir ses tâches.`)
    }
    formOpen.value = false
  } catch (error) {
    ui.notify('Opération impossible', 'error', getApiErrorMessage(error))
  } finally {
    submitting.value = false
  }
}

async function remove(project: Project) {
  if (!window.confirm(`Supprimer définitivement le projet « ${project.name} » et toutes ses tâches ?`)) return
  try {
    await projects.remove(project.id)
    formOpen.value = false
    ui.notify('Projet supprimé', 'info')
  } catch (error) {
    ui.notify('Suppression impossible', 'error', getApiErrorMessage(error))
  }
}

onMounted(async () => {
  const [, userPage] = await Promise.all([projects.fetchAll(), usersApi.list({ page_size: 100 })])
  users.value = userPage.results
  if (route.query.create === '1') {
    openCreate()
    await router.replace({ name: 'projects' })
  }
})
</script>

<template>
  <div class="space-y-7">
    <section class="flex flex-col justify-between gap-5 lg:flex-row lg:items-end">
      <div><p class="text-sm font-bold text-brand-700">Portefeuille de projets</p><h2 class="mt-2 text-3xl font-black tracking-[-0.04em] text-gray-950">Organisez le travail sans perdre la vue d'ensemble.</h2><p class="mt-2 text-sm leading-6 text-gray-500">Créez les projets, constituez les équipes et suivez leur progression en temps réel.</p></div>
      <BaseButton @click="openCreate"><Plus :size="17" />Nouveau projet</BaseButton>
    </section>

    <section class="flex flex-col gap-3 rounded-2xl border border-gray-100 bg-white p-4 shadow-sm sm:flex-row">
      <label class="relative min-w-0 flex-1"><Search :size="18" class="pointer-events-none absolute left-3.5 top-3 text-gray-400" /><input v-model="search" class="focus-ring w-full rounded-xl border border-gray-200 py-2.5 pl-10 pr-4 text-sm" placeholder="Rechercher un projet, un manager…" /></label>
      <label class="relative sm:w-52"><SlidersHorizontal :size="17" class="pointer-events-none absolute left-3.5 top-3 text-gray-400" /><select v-model="statusFilter" class="focus-ring w-full appearance-none rounded-xl border border-gray-200 bg-white py-2.5 pl-10 pr-4 text-sm font-semibold text-gray-700"><option value="ALL">Tous les statuts</option><option value="PLANNING">Planification</option><option value="ACTIVE">Actifs</option><option value="ON_HOLD">En pause</option><option value="COMPLETED">Terminés</option></select></label>
    </section>

    <div v-if="projects.loading" class="grid gap-5 md:grid-cols-2 xl:grid-cols-3"><div v-for="index in 6" :key="index" class="h-80 animate-pulse rounded-2xl bg-white" /></div>
    <div v-else-if="filteredProjects.length" class="grid gap-5 md:grid-cols-2 xl:grid-cols-3">
      <ProjectCard v-for="project in filteredProjects" :key="project.id" :project="project" :can-edit="auth.isAdmin || project.manager.id === auth.user?.id" @edit="openEdit" />
    </div>
    <EmptyState v-else title="Aucun projet trouvé" description="Modifiez vos filtres ou créez un premier projet pour commencer à organiser le travail."><BaseButton @click="openCreate"><Plus :size="16" />Créer un projet</BaseButton></EmptyState>

    <ProjectFormModal :open="formOpen" :project="editing" :users="users" :loading="submitting" @close="formOpen = false" @submit="save" @remove="remove" />
  </div>
</template>
