<script setup lang="ts">
import { CalendarDays, CheckCircle2, ChevronLeft, Pencil, Plus, Trash2, Users } from 'lucide-vue-next'
import { computed, onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'

import { usersApi } from '@/api'
import { getApiErrorMessage } from '@/api/client'
import BaseButton from '@/components/common/BaseButton.vue'
import ProgressBar from '@/components/common/ProgressBar.vue'
import StatusBadge from '@/components/common/StatusBadge.vue'
import UserAvatar from '@/components/common/UserAvatar.vue'
import ProjectFormModal from '@/components/projects/ProjectFormModal.vue'
import KanbanBoard from '@/components/tasks/KanbanBoard.vue'
import TaskDetailsModal from '@/components/tasks/TaskDetailsModal.vue'
import TaskFormModal from '@/components/tasks/TaskFormModal.vue'
import { useAuthStore } from '@/stores/auth'
import { useProjectsStore } from '@/stores/projects'
import { useTasksStore } from '@/stores/tasks'
import { useUiStore } from '@/stores/ui'
import type { ProjectPayload, Task, TaskPayload, TaskStatus, User } from '@/types'
import { formatDate, formatDateTime, projectStatusLabels } from '@/utils/format'

const route = useRoute()
const router = useRouter()
const auth = useAuthStore()
const projects = useProjectsStore()
const tasks = useTasksStore()
const ui = useUiStore()

const projectId = computed(() => Number(route.params.id))
const project = computed(() => projects.current)
const users = ref<User[]>([])
type ProjectTab = 'board' | 'overview' | 'members'
const tabs: { id: ProjectTab; label: string }[] = [
  { id: 'board', label: 'Kanban' },
  { id: 'overview', label: 'Vue d’ensemble' },
  { id: 'members', label: 'Membres' },
]
const activeTab = ref<ProjectTab>('board')
const taskFormOpen = ref(false)
const taskDetailsOpen = ref(false)
const projectFormOpen = ref(false)
const editingTask = ref<Task | null>(null)
const selectedTask = ref<Task | null>(null)
const initialStatus = ref<TaskStatus>('TODO')
const submitting = ref(false)
const commentsLoading = ref(false)
const memberToAdd = ref<number | null>(null)

const canManage = computed(() => Boolean(project.value && auth.user && (auth.isAdmin || project.value.manager.id === auth.user.id)))
const selectedComments = computed(() => (selectedTask.value ? tasks.comments[selectedTask.value.id] ?? [] : []))
const canDeleteSelectedTask = computed(() => Boolean(selectedTask.value && auth.user && (canManage.value || selectedTask.value.created_by.id === auth.user.id)))

const activityLabels: Record<string, string> = {
  PROJECT_CREATED: 'Projet créé', PROJECT_UPDATED: 'Projet mis à jour', MEMBER_ADDED: 'Membre ajouté', MEMBER_REMOVED: 'Membre retiré',
  TASK_CREATED: 'Tâche créée', TASK_UPDATED: 'Tâche modifiée', TASK_MOVED: 'Tâche déplacée', TASK_DELETED: 'Tâche supprimée',
  COMMENT_ADDED: 'Commentaire ajouté', COMMENT_UPDATED: 'Commentaire modifié', COMMENT_DELETED: 'Commentaire supprimé',
}

async function loadProject() {
  try {
    const [, , userPage] = await Promise.all([
      projects.fetchOne(projectId.value),
      tasks.fetchForProject(projectId.value),
      usersApi.list({ page_size: 100 }),
      projects.fetchActivity(projectId.value),
    ])
    users.value = userPage.results
  } catch (error) {
    ui.notify('Projet inaccessible', 'error', getApiErrorMessage(error))
    await router.push({ name: 'projects' })
  }
}

function openCreateTask(status: TaskStatus = 'TODO') {
  editingTask.value = null
  initialStatus.value = status
  taskFormOpen.value = true
}

function openTask(task: Task) {
  selectedTask.value = task
  taskDetailsOpen.value = true
  commentsLoading.value = true
  void tasks.fetchComments(task.id).finally(() => { commentsLoading.value = false })
}

function editTask(task: Task) {
  selectedTask.value = null
  taskDetailsOpen.value = false
  editingTask.value = task
  initialStatus.value = task.status
  taskFormOpen.value = true
}

async function saveTask(payload: TaskPayload) {
  submitting.value = true
  try {
    if (editingTask.value) {
      await tasks.update(editingTask.value.id, payload)
      ui.notify('Tâche mise à jour')
    } else {
      await tasks.create(payload)
      ui.notify('Tâche créée')
    }
    taskFormOpen.value = false
    await Promise.all([projects.fetchOne(projectId.value), projects.fetchActivity(projectId.value)])
  } catch (error) {
    ui.notify('Enregistrement impossible', 'error', getApiErrorMessage(error))
  } finally {
    submitting.value = false
  }
}

async function moveTask(task: Task, status: TaskStatus, position: number) {
  try {
    await tasks.move(task.id, status, position)
    await Promise.all([projects.fetchOne(projectId.value), projects.fetchActivity(projectId.value)])
  } catch (error) {
    ui.notify('Déplacement impossible', 'error', getApiErrorMessage(error))
    await tasks.fetchForProject(projectId.value)
  }
}

async function removeTask(task: Task) {
  if (!window.confirm(`Supprimer la tâche « ${task.title} » ?`)) return
  try {
    await tasks.remove(task.id)
    taskDetailsOpen.value = false
    selectedTask.value = null
    await Promise.all([projects.fetchOne(projectId.value), projects.fetchActivity(projectId.value)])
    ui.notify('Tâche supprimée', 'info')
  } catch (error) {
    ui.notify('Suppression impossible', 'error', getApiErrorMessage(error))
  }
}

async function addComment(body: string) {
  if (!selectedTask.value) return
  try {
    await tasks.addComment(selectedTask.value.id, body)
    await projects.fetchActivity(projectId.value)
  } catch (error) {
    ui.notify('Commentaire non envoyé', 'error', getApiErrorMessage(error))
  }
}

async function saveProject(payload: ProjectPayload) {
  submitting.value = true
  try {
    await projects.update(projectId.value, payload)
    projectFormOpen.value = false
    ui.notify('Projet mis à jour')
  } catch (error) {
    ui.notify('Mise à jour impossible', 'error', getApiErrorMessage(error))
  } finally {
    submitting.value = false
  }
}

async function deleteProject() {
  if (!project.value || !window.confirm(`Supprimer définitivement « ${project.value.name} » ?`)) return
  try {
    await projects.remove(project.value.id)
    ui.notify('Projet supprimé', 'info')
    await router.push({ name: 'projects' })
  } catch (error) {
    ui.notify('Suppression impossible', 'error', getApiErrorMessage(error))
  }
}

async function addMember() {
  if (!memberToAdd.value) return
  try {
    await projects.addMember(projectId.value, memberToAdd.value)
    await projects.fetchActivity(projectId.value)
    memberToAdd.value = null
    ui.notify('Membre ajouté')
  } catch (error) {
    ui.notify("Ajout impossible", 'error', getApiErrorMessage(error))
  }
}

async function removeMember(user: User) {
  if (!window.confirm(`Retirer ${user.name} de ce projet ?`)) return
  try {
    await projects.removeMember(projectId.value, user.id)
    await projects.fetchActivity(projectId.value)
    ui.notify('Membre retiré', 'info')
  } catch (error) {
    ui.notify('Retrait impossible', 'error', getApiErrorMessage(error))
  }
}

onMounted(loadProject)
</script>

<template>
  <div v-if="project" class="space-y-7">
    <section>
      <RouterLink :to="{ name: 'projects' }" class="inline-flex items-center gap-1.5 text-sm font-bold text-gray-500 hover:text-brand-700"><ChevronLeft :size="17" />Tous les projets</RouterLink>
      <div class="mt-5 flex flex-col justify-between gap-5 xl:flex-row xl:items-start">
        <div class="min-w-0">
          <div class="flex flex-wrap items-center gap-3"><span class="h-3 w-3 rounded-full" :style="{ backgroundColor: project.color }" /><StatusBadge :label="projectStatusLabels[project.status]" :tone="project.status === 'COMPLETED' ? 'green' : project.status === 'ACTIVE' ? 'blue' : project.status === 'ON_HOLD' ? 'amber' : 'gray'" /></div>
          <h2 class="mt-3 text-3xl font-black tracking-[-0.04em] text-gray-950 sm:text-4xl">{{ project.name }}</h2>
          <p class="mt-3 max-w-3xl text-sm leading-7 text-gray-500">{{ project.description || 'Aucune description pour ce projet.' }}</p>
        </div>
        <div class="flex flex-wrap gap-3"><BaseButton v-if="canManage" variant="secondary" @click="projectFormOpen = true"><Pencil :size="16" />Modifier</BaseButton><BaseButton @click="openCreateTask()"><Plus :size="17" />Nouvelle tâche</BaseButton></div>
      </div>
    </section>

    <section class="grid gap-4 rounded-2xl border border-gray-100 bg-white p-5 shadow-sm sm:grid-cols-2 xl:grid-cols-[1.4fr_repeat(3,0.6fr)]">
      <div class="border-gray-100 xl:border-r xl:pr-6"><ProgressBar :value="project.progress" :color="project.color" /></div>
      <div class="flex items-center gap-3"><span class="rounded-xl bg-gray-100 p-2.5 text-gray-600"><CheckCircle2 :size="19" /></span><div><p class="text-xl font-black text-gray-950">{{ project.task_counts.done }}/{{ project.task_counts.total }}</p><p class="text-xs text-gray-500">Tâches terminées</p></div></div>
      <div class="flex items-center gap-3"><span class="rounded-xl bg-gray-100 p-2.5 text-gray-600"><Users :size="19" /></span><div><p class="text-xl font-black text-gray-950">{{ project.member_count }}</p><p class="text-xs text-gray-500">Membres</p></div></div>
      <div class="flex items-center gap-3"><span class="rounded-xl bg-gray-100 p-2.5 text-gray-600"><CalendarDays :size="19" /></span><div><p class="text-sm font-black text-gray-950">{{ formatDate(project.end_date) }}</p><p class="text-xs text-gray-500">Date de fin</p></div></div>
    </section>

    <nav class="flex gap-1 overflow-x-auto rounded-xl border border-gray-100 bg-white p-1.5 shadow-sm">
      <button v-for="tab in tabs" :key="tab.id" class="whitespace-nowrap rounded-lg px-4 py-2 text-sm font-bold transition" :class="activeTab === tab.id ? 'bg-gray-950 text-white' : 'text-gray-500 hover:bg-gray-100 hover:text-gray-900'" @click="activeTab = tab.id">{{ tab.label }}</button>
    </nav>

    <KanbanBoard v-if="activeTab === 'board'" :tasks="tasks.items" @move="moveTask" @select="openTask" @create="openCreateTask" />

    <section v-else-if="activeTab === 'overview'" class="grid gap-6 xl:grid-cols-[1fr_0.8fr]">
      <article class="rounded-2xl border border-gray-100 bg-white p-6 shadow-sm">
        <p class="text-xs font-bold uppercase tracking-[0.14em] text-gray-400">Informations</p><h3 class="mt-1 text-lg font-black text-gray-950">Cadre du projet</h3>
        <dl class="mt-6 grid gap-5 sm:grid-cols-2">
          <div class="rounded-xl bg-gray-50 p-4"><dt class="text-xs font-bold text-gray-400">Manager</dt><dd class="mt-2 flex items-center gap-3"><UserAvatar :name="project.manager.name" :avatar-url="project.manager.avatar_url" size="sm" /><span class="text-sm font-bold text-gray-900">{{ project.manager.name }}</span></dd></div>
          <div class="rounded-xl bg-gray-50 p-4"><dt class="text-xs font-bold text-gray-400">Période</dt><dd class="mt-2 text-sm font-bold text-gray-900">{{ formatDate(project.start_date) }} → {{ formatDate(project.end_date) }}</dd></div>
          <div class="rounded-xl bg-gray-50 p-4"><dt class="text-xs font-bold text-gray-400">À faire</dt><dd class="mt-2 text-2xl font-black text-gray-950">{{ project.task_counts.todo }}</dd></div>
          <div class="rounded-xl bg-gray-50 p-4"><dt class="text-xs font-bold text-gray-400">En cours</dt><dd class="mt-2 text-2xl font-black text-brand-700">{{ project.task_counts.in_progress }}</dd></div>
        </dl>
      </article>
      <article class="rounded-2xl border border-gray-100 bg-white p-6 shadow-sm">
        <p class="text-xs font-bold uppercase tracking-[0.14em] text-gray-400">Journal</p><h3 class="mt-1 text-lg font-black text-gray-950">Activité récente</h3>
        <div class="mt-6 space-y-5">
          <div v-for="activity in projects.activity.slice(0, 8)" :key="activity.id" class="flex gap-3"><span class="mt-1 h-2.5 w-2.5 shrink-0 rounded-full bg-brand-400" /><div><p class="text-sm font-bold text-gray-800">{{ activityLabels[activity.action] ?? activity.action }}</p><p class="mt-1 text-xs text-gray-500">{{ activity.actor?.name ?? 'Système' }} · {{ formatDateTime(activity.created_at) }}</p></div></div>
          <p v-if="!projects.activity.length" class="py-8 text-center text-sm text-gray-500">Aucune activité enregistrée.</p>
        </div>
      </article>
    </section>

    <section v-else class="grid gap-6 xl:grid-cols-[1fr_360px]">
      <article class="rounded-2xl border border-gray-100 bg-white p-6 shadow-sm">
        <p class="text-xs font-bold uppercase tracking-[0.14em] text-gray-400">Équipe projet</p><h3 class="mt-1 text-lg font-black text-gray-950">{{ project.member_count }} membre{{ project.member_count > 1 ? 's' : '' }}</h3>
        <div class="mt-6 divide-y divide-gray-100">
          <div v-for="member in project.members" :key="member.id" class="flex items-center gap-4 py-4 first:pt-0 last:pb-0"><UserAvatar :name="member.name" :avatar-url="member.avatar_url" /><div class="min-w-0 flex-1"><p class="truncate text-sm font-bold text-gray-900">{{ member.name }}</p><p class="truncate text-xs text-gray-500">{{ member.job_title || member.email }}</p></div><StatusBadge :label="member.id === project.manager.id ? 'Manager' : 'Membre'" :tone="member.id === project.manager.id ? 'purple' : 'gray'" /><button v-if="canManage && member.id !== project.manager.id" class="rounded-lg p-2 text-gray-400 hover:bg-red-50 hover:text-red-600" title="Retirer" @click="removeMember(member)"><Trash2 :size="16" /></button></div>
        </div>
      </article>
      <aside v-if="canManage" class="h-fit rounded-2xl border border-gray-100 bg-white p-6 shadow-sm"><h3 class="text-lg font-black text-gray-950">Ajouter un membre</h3><p class="mt-2 text-sm leading-6 text-gray-500">Sélectionnez une personne de l'organisation pour l'intégrer au projet.</p><select v-model.number="memberToAdd" class="focus-ring mt-5 w-full rounded-xl border border-gray-200 bg-white px-3.5 py-3 text-sm"><option :value="null">Choisir une personne</option><option v-for="user in users.filter((user) => !project?.members.some((member) => member.id === user.id))" :key="user.id" :value="user.id">{{ user.name }} — {{ user.email }}</option></select><BaseButton class="mt-3 w-full" :disabled="!memberToAdd" @click="addMember"><Plus :size="16" />Ajouter au projet</BaseButton></aside>
    </section>

    <TaskFormModal :open="taskFormOpen" :project-id="project.id" :members="project.members" :task="editingTask" :initial-status="initialStatus" :loading="submitting" @close="taskFormOpen = false" @submit="saveTask" />
    <TaskDetailsModal :open="taskDetailsOpen" :task="selectedTask" :comments="selectedComments" :loading-comments="commentsLoading" :can-delete="canDeleteSelectedTask" @close="taskDetailsOpen = false" @edit="editTask" @remove="removeTask" @add-comment="addComment" />
    <ProjectFormModal :open="projectFormOpen" :project="project" :users="users" :loading="submitting" @close="projectFormOpen = false" @submit="saveProject" @remove="deleteProject" />
  </div>

  <div v-else class="space-y-5"><div class="h-10 w-64 animate-pulse rounded-xl bg-white" /><div class="h-40 animate-pulse rounded-2xl bg-white" /><div class="h-96 animate-pulse rounded-2xl bg-white" /></div>
</template>
