<script setup lang="ts">
import { Mail, Search, ShieldCheck, UsersRound } from 'lucide-vue-next'
import { computed, onMounted, ref } from 'vue'

import { usersApi } from '@/api'
import { getApiErrorMessage } from '@/api/client'
import StatusBadge from '@/components/common/StatusBadge.vue'
import UserAvatar from '@/components/common/UserAvatar.vue'
import { useAuthStore } from '@/stores/auth'
import { useUiStore } from '@/stores/ui'
import type { User, UserRole } from '@/types'
import { roleLabels } from '@/utils/format'

const auth = useAuthStore()
const ui = useUiStore()
const users = ref<User[]>([])
const loading = ref(true)
const search = ref('')
const updatingId = ref<number | null>(null)

const filteredUsers = computed(() => {
  const query = search.value.toLowerCase().trim()
  return users.value.filter((user) => !query || `${user.name} ${user.email} ${user.job_title} ${user.role}`.toLowerCase().includes(query))
})

function roleTone(role: UserRole) {
  return role === 'ADMIN' ? 'red' : role === 'MANAGER' ? 'purple' : 'gray'
}

async function updateRole(user: User, role: UserRole) {
  if (role === user.role) return
  updatingId.value = user.id
  try {
    const updated = await usersApi.updateRole(user.id, role)
    users.value = users.value.map((item) => (item.id === updated.id ? updated : item))
    ui.notify('Rôle mis à jour', 'success', `${updated.name} est maintenant ${roleLabels[updated.role].toLowerCase()}.`)
  } catch (error) {
    ui.notify('Modification impossible', 'error', getApiErrorMessage(error))
  } finally {
    updatingId.value = null
  }
}

onMounted(async () => {
  try {
    const page = await usersApi.list({ page_size: 100, ordering: 'first_name,last_name' })
    users.value = page.results
  } catch (error) {
    ui.notify("Impossible de charger l'équipe", 'error', getApiErrorMessage(error))
  } finally {
    loading.value = false
  }
})
</script>

<template>
  <div class="space-y-7">
    <section class="flex flex-col justify-between gap-5 lg:flex-row lg:items-end">
      <div><p class="text-sm font-bold text-brand-700">Annuaire interne</p><h2 class="mt-2 text-3xl font-black tracking-[-0.04em] text-gray-950">Les personnes derrière les projets.</h2><p class="mt-2 text-sm leading-6 text-gray-500">Consultez les profils et attribuez les responsabilités appropriées.</p></div>
      <div class="flex items-center gap-3 rounded-2xl border border-gray-100 bg-white px-4 py-3 shadow-sm"><span class="rounded-xl bg-brand-50 p-2 text-brand-700"><UsersRound :size="20" /></span><div><p class="text-xl font-black text-gray-950">{{ users.length }}</p><p class="text-xs text-gray-500">Collaborateurs actifs</p></div></div>
    </section>

    <label class="relative block max-w-xl"><Search :size="18" class="pointer-events-none absolute left-3.5 top-3.5 text-gray-400" /><input v-model="search" class="focus-ring w-full rounded-xl border border-gray-200 bg-white py-3 pl-10 pr-4 text-sm shadow-sm" placeholder="Rechercher par nom, e-mail, poste ou rôle…" /></label>

    <div v-if="loading" class="grid gap-4 md:grid-cols-2 xl:grid-cols-3"><div v-for="index in 6" :key="index" class="h-48 animate-pulse rounded-2xl bg-white" /></div>
    <div v-else class="grid gap-4 md:grid-cols-2 xl:grid-cols-3">
      <article v-for="user in filteredUsers" :key="user.id" class="rounded-2xl border border-gray-100 bg-white p-5 shadow-sm">
        <div class="flex items-start gap-4"><UserAvatar :name="user.name" :avatar-url="user.avatar_url" size="lg" /><div class="min-w-0 flex-1"><div class="flex flex-wrap items-center gap-2"><h3 class="truncate text-base font-black text-gray-950">{{ user.name }}</h3><StatusBadge :label="roleLabels[user.role]" :tone="roleTone(user.role)" /></div><p class="mt-1 truncate text-sm text-gray-500">{{ user.job_title || 'Fonction non renseignée' }}</p><a :href="`mailto:${user.email}`" class="mt-3 flex items-center gap-2 truncate text-xs font-semibold text-gray-500 hover:text-brand-700"><Mail :size="14" />{{ user.email }}</a></div></div>
        <div v-if="auth.isAdmin" class="mt-5 border-t border-gray-100 pt-4"><label class="flex items-center justify-between gap-3 text-xs font-bold text-gray-500"><span class="flex items-center gap-2"><ShieldCheck :size="15" />Rôle applicatif</span><select :value="user.role" :disabled="updatingId === user.id || user.id === auth.user?.id" class="focus-ring rounded-lg border border-gray-200 bg-white px-2.5 py-2 text-xs font-bold text-gray-700 disabled:opacity-50" @change="updateRole(user, ($event.target as HTMLSelectElement).value as UserRole)"><option value="MEMBER">Membre</option><option value="MANAGER">Manager</option><option value="ADMIN">Administrateur</option></select></label></div>
      </article>
    </div>
  </div>
</template>
