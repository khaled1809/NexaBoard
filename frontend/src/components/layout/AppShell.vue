<script setup lang="ts">
import {
  FolderKanban,
  LayoutDashboard,
  LogOut,
  Menu,
  Settings,
  Sparkles,
  Users,
  X,
} from 'lucide-vue-next'
import { computed, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'

import UserAvatar from '@/components/common/UserAvatar.vue'
import { useAuthStore } from '@/stores/auth'

const route = useRoute()
const router = useRouter()
const auth = useAuthStore()
const mobileOpen = ref(false)

const navigation = [
  { name: 'dashboard', label: 'Tableau de bord', icon: LayoutDashboard },
  { name: 'projects', label: 'Projets', icon: FolderKanban },
  { name: 'team', label: 'Équipe', icon: Users },
  { name: 'profile', label: 'Mon profil', icon: Settings },
]

const pageTitle = computed(() => String(route.meta.title ?? 'NexaBoard'))

async function logout() {
  await auth.logout()
  await router.push({ name: 'login' })
}
</script>

<template>
  <div class="min-h-screen lg:flex">
    <button
      v-if="mobileOpen"
      class="fixed inset-0 z-30 bg-gray-950/40 lg:hidden"
      aria-label="Fermer la navigation"
      @click="mobileOpen = false"
    />

    <aside
      class="fixed inset-y-0 left-0 z-40 flex w-72 flex-col border-r border-white/10 bg-gray-950 text-white transition-transform lg:sticky lg:translate-x-0"
      :class="mobileOpen ? 'translate-x-0' : '-translate-x-full'"
    >
      <div class="flex h-20 items-center justify-between px-6">
        <RouterLink :to="{ name: 'dashboard' }" class="flex items-center gap-3" @click="mobileOpen = false">
          <span class="grid h-10 w-10 place-items-center rounded-xl bg-brand-500 shadow-lg shadow-brand-500/30"><Sparkles :size="21" /></span>
          <div><p class="text-lg font-black tracking-tight">NexaBoard</p><p class="text-[11px] font-medium text-gray-400">PROJECT WORKSPACE</p></div>
        </RouterLink>
        <button class="rounded-lg p-2 text-gray-400 hover:bg-white/10 lg:hidden" @click="mobileOpen = false"><X :size="20" /></button>
      </div>

      <nav class="flex-1 space-y-2 px-4 py-5">
        <RouterLink
          v-for="item in navigation"
          :key="item.name"
          :to="{ name: item.name }"
          class="flex items-center gap-3 rounded-xl px-4 py-3 text-sm font-semibold transition"
          :class="route.name === item.name || (item.name === 'projects' && route.name === 'project-detail') ? 'bg-white text-gray-950 shadow-sm' : 'text-gray-400 hover:bg-white/[0.08] hover:text-white'"
          @click="mobileOpen = false"
        >
          <component :is="item.icon" :size="19" />
          {{ item.label }}
        </RouterLink>
      </nav>

      <div class="m-4 rounded-2xl border border-white/10 bg-white/5 p-4">
        <div class="flex items-center gap-3">
          <UserAvatar :name="auth.user?.name ?? ''" :avatar-url="auth.user?.avatar_url" size="sm" />
          <div class="min-w-0 flex-1">
            <p class="truncate text-sm font-bold">{{ auth.user?.name }}</p>
            <p class="truncate text-xs text-gray-400">{{ auth.user?.job_title || auth.user?.role }}</p>
          </div>
          <button class="rounded-lg p-2 text-gray-400 hover:bg-white/10 hover:text-white" title="Déconnexion" @click="logout">
            <LogOut :size="17" />
          </button>
        </div>
      </div>
    </aside>

    <div class="min-w-0 flex-1">
      <header class="sticky top-0 z-20 flex h-20 items-center justify-between border-b border-gray-200/80 bg-[#f7f8fc]/90 px-4 backdrop-blur-xl sm:px-8">
        <div class="flex items-center gap-3">
          <button class="focus-ring rounded-xl border border-gray-200 bg-white p-2.5 text-gray-700 shadow-sm lg:hidden" @click="mobileOpen = true">
            <Menu :size="20" />
          </button>
          <div>
            <p class="text-xs font-bold uppercase tracking-[0.16em] text-brand-600">Espace de travail</p>
            <h1 class="text-xl font-black tracking-tight text-gray-950">{{ pageTitle }}</h1>
          </div>
        </div>
        <div class="hidden items-center gap-3 sm:flex">
          <span class="rounded-full border border-gray-200 bg-white px-3 py-1.5 text-xs font-bold text-gray-600">{{ auth.user?.role }}</span>
          <UserAvatar :name="auth.user?.name ?? ''" :avatar-url="auth.user?.avatar_url" size="sm" />
        </div>
      </header>

      <main class="mx-auto w-full max-w-[1600px] p-4 sm:p-8">
        <slot />
      </main>
    </div>
  </div>
</template>
