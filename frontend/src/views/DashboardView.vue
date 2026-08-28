<script setup lang="ts">
import { AlertTriangle, ArrowRight, CheckCircle2, Clock3, FolderKanban, Plus } from 'lucide-vue-next'
import { computed, onMounted } from 'vue'

import BaseButton from '@/components/common/BaseButton.vue'
import UserAvatar from '@/components/common/UserAvatar.vue'
import ProjectProgressList from '@/components/dashboard/ProjectProgressList.vue'
import StatCard from '@/components/dashboard/StatCard.vue'
import StatusChart from '@/components/dashboard/StatusChart.vue'
import { useAuthStore } from '@/stores/auth'
import { useDashboardStore } from '@/stores/dashboard'
import { formatDateTime, priorityLabels } from '@/utils/format'

const auth = useAuthStore()
const dashboard = useDashboardStore()

const greeting = computed(() => {
  const hour = new Date().getHours()
  return hour < 12 ? 'Bonjour' : hour < 18 ? 'Bon après-midi' : 'Bonsoir'
})

const activityLabels: Record<string, string> = {
  PROJECT_CREATED: 'a créé le projet',
  PROJECT_UPDATED: 'a mis à jour le projet',
  MEMBER_ADDED: 'a ajouté un membre',
  MEMBER_REMOVED: 'a retiré un membre',
  TASK_CREATED: 'a créé une tâche',
  TASK_UPDATED: 'a modifié une tâche',
  TASK_MOVED: 'a déplacé une tâche',
  TASK_DELETED: 'a supprimé une tâche',
  COMMENT_ADDED: 'a ajouté un commentaire',
  COMMENT_UPDATED: 'a modifié un commentaire',
  COMMENT_DELETED: 'a supprimé un commentaire',
}

onMounted(() => dashboard.fetch())
</script>

<template>
  <div class="space-y-8">
    <section class="flex flex-col justify-between gap-5 lg:flex-row lg:items-end">
      <div>
        <p class="text-sm font-bold text-brand-700">{{ greeting }}, {{ auth.user?.first_name || auth.user?.name }}.</p>
        <h2 class="mt-2 text-3xl font-black tracking-[-0.04em] text-gray-950">Voici l'essentiel de votre activité.</h2>
        <p class="mt-2 text-sm leading-6 text-gray-500">Identifiez les blocages, surveillez les échéances et gardez les projets en mouvement.</p>
      </div>
      <RouterLink :to="{ name: 'projects', query: { create: '1' } }"><BaseButton><Plus :size="17" />Nouveau projet</BaseButton></RouterLink>
    </section>

    <template v-if="dashboard.data">
      <section class="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <StatCard label="Projets" :value="dashboard.data.summary.projects" detail="Projets accessibles" :icon="FolderKanban" />
        <StatCard label="Tâches terminées" :value="dashboard.data.summary.completed_tasks" :detail="`${dashboard.data.summary.completion_rate}% de réalisation`" :icon="CheckCircle2" tone="green" />
        <StatCard label="En cours" :value="dashboard.data.summary.in_progress_tasks" detail="Travail actuellement actif" :icon="Clock3" tone="amber" />
        <StatCard label="En retard" :value="dashboard.data.summary.overdue_tasks" detail="Échéances à traiter" :icon="AlertTriangle" tone="red" />
      </section>

      <section class="grid gap-6 xl:grid-cols-[0.8fr_1.2fr]">
        <article class="rounded-2xl border border-gray-100 bg-white p-6 shadow-sm">
          <div><p class="text-xs font-bold uppercase tracking-[0.14em] text-gray-400">Répartition</p><h3 class="mt-1 text-lg font-black text-gray-950">État des tâches</h3></div>
          <StatusChart :values="dashboard.data.tasks_by_status" />
        </article>
        <article class="rounded-2xl border border-gray-100 bg-white p-6 shadow-sm">
          <div class="mb-6 flex items-center justify-between"><div><p class="text-xs font-bold uppercase tracking-[0.14em] text-gray-400">Portefeuille</p><h3 class="mt-1 text-lg font-black text-gray-950">Progression des projets</h3></div><RouterLink :to="{ name: 'projects' }" class="flex items-center gap-1 text-xs font-bold text-brand-700">Tout voir<ArrowRight :size="15" /></RouterLink></div>
          <ProjectProgressList v-if="dashboard.data.project_progress.length" :projects="dashboard.data.project_progress" />
          <p v-else class="py-14 text-center text-sm text-gray-500">Aucun projet à afficher.</p>
        </article>
      </section>

      <section class="grid gap-6 xl:grid-cols-2">
        <article class="rounded-2xl border border-gray-100 bg-white p-6 shadow-sm">
          <div class="mb-5"><p class="text-xs font-bold uppercase tracking-[0.14em] text-gray-400">Calendrier</p><h3 class="mt-1 text-lg font-black text-gray-950">Prochaines échéances</h3></div>
          <div v-if="dashboard.data.upcoming_deadlines.length" class="divide-y divide-gray-100">
            <RouterLink v-for="task in dashboard.data.upcoming_deadlines" :key="task.id" :to="{ name: 'project-detail', params: { id: task.project } }" class="group flex items-center gap-4 py-4 first:pt-0 last:pb-0">
              <span class="grid h-12 w-12 shrink-0 place-items-center rounded-xl bg-gray-100 text-center"><strong class="block text-sm text-gray-800">{{ new Date(`${task.due_date}T12:00:00`).getDate() }}</strong><small class="text-[10px] font-bold uppercase text-gray-400">{{ new Intl.DateTimeFormat('fr-FR', { month: 'short' }).format(new Date(`${task.due_date}T12:00:00`)) }}</small></span>
              <div class="min-w-0 flex-1"><p class="truncate text-sm font-bold text-gray-900 group-hover:text-brand-700">{{ task.title }}</p><p class="mt-1 truncate text-xs text-gray-500">{{ task.project_name }} · {{ priorityLabels[task.priority] }}</p></div>
              <UserAvatar v-if="task.assigned_to" :name="task.assigned_to.name" :avatar-url="task.assigned_to.avatar_url" size="sm" />
            </RouterLink>
          </div>
          <p v-else class="py-14 text-center text-sm text-gray-500">Aucune échéance à venir.</p>
        </article>

        <article class="rounded-2xl border border-gray-100 bg-white p-6 shadow-sm">
          <div class="mb-5"><p class="text-xs font-bold uppercase tracking-[0.14em] text-gray-400">Collaboration</p><h3 class="mt-1 text-lg font-black text-gray-950">Activité récente</h3></div>
          <div v-if="dashboard.data.recent_activity.length" class="space-y-5">
            <div v-for="activity in dashboard.data.recent_activity" :key="activity.id" class="flex gap-3">
              <UserAvatar :name="activity.actor?.name ?? 'Système'" :avatar-url="activity.actor?.avatar_url" size="sm" />
              <div class="min-w-0 flex-1"><p class="text-sm leading-5 text-gray-600"><strong class="text-gray-900">{{ activity.actor?.name ?? 'Le système' }}</strong> {{ activityLabels[activity.action] ?? 'a effectué une action' }} <strong v-if="activity.metadata.title || activity.metadata.name" class="text-gray-900">« {{ activity.metadata.title || activity.metadata.name }} »</strong></p><p class="mt-1 text-xs text-gray-400">{{ formatDateTime(activity.created_at) }}</p></div>
            </div>
          </div>
          <p v-else class="py-14 text-center text-sm text-gray-500">Aucune activité récente.</p>
        </article>
      </section>
    </template>

    <div v-else class="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
      <div v-for="index in 4" :key="index" class="h-36 animate-pulse rounded-2xl bg-white" />
    </div>
  </div>
</template>
